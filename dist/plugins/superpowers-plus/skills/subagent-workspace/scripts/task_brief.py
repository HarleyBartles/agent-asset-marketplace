#!/usr/bin/env python3
"""(mixed: extract task text; --check previews, --apply writes the brief)"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import List, Optional, Tuple

from workspace import atomic_write_text, resolve_plan_reference, workspace_path


TASK_HEADING = re.compile(r"^(#{1,6})[ \t]+Task[ \t]+([A-Za-z0-9]+(?:\.[A-Za-z0-9]+)*)(?=[ \t:]|$)")
GENERIC_HEADING = re.compile(r"^(#{1,6})[ \t]+\S")
SHAPED_TASK_HEADING = re.compile(r"^#{1,6}[ \t]+\S+[ \t]+[A-Za-z0-9.]*[0-9]")
GROUP_HEADING = re.compile(
    r"^#{1,6}[ \t]+(?:Chunk|Phase|Wave|Stage|Part|Milestone|Batch|Group)"
    r"(?:[ \t]+[0-9IVXivxA-Za-z]+|[ \t]*(?::|—|–|-))"
)
WORKER_QUOTE = re.compile(r"^>[ \t]*\*\*For agentic workers:\*\*")


class ExtractionError(Exception):
    def __init__(self, message: str, code: int):
        super().__init__(message)
        self.code = code


def _task_heading(line: str) -> Tuple[Optional[int], Optional[str]]:
    match = TASK_HEADING.match(line)
    if not match or not any(char.isdigit() for char in match.group(2)):
        return None, None
    return len(match.group(1)), match.group(2)


def _fence_step(line: str, state: dict, line_number: int) -> None:
    stripped = line.lstrip(" ")
    leading = len(line) - len(stripped)
    if leading > 3:
        return
    if not state["in"]:
        match = re.match(r"^(`{3,}|~{3,})", stripped)
        if not match:
            return
        marker = match.group(1)
        if marker.startswith("`") and "`" in stripped[len(marker) :]:
            return
        state.update({"in": True, "char": marker[0], "length": len(marker), "line": line_number, "hidden": False})
        return
    close = re.match(rf"^{re.escape(state['char'])}{{{state['length']},}}[ \t]*$", stripped)
    if close:
        state["in"] = False


def _scan_lines(lines: List[str]):
    state = {"in": False, "char": "`", "length": 0, "line": 0, "hidden": False}
    scanned = []
    for index, line in enumerate(lines, 1):
        in_fence = bool(state["in"])
        level, task_id = _task_heading(line)
        scanned.append((index, line, in_fence, level, task_id))
        if in_fence and re.match(r"^#{1,6}[ \t]+Task[ \t]", line):
            state["hidden"] = True
        _fence_step(line, state, index)
    return scanned, state


def _preamble(lines: List[str], end_index: int) -> List[str]:
    raw = lines[:end_index]
    cleaned = []
    skipping_worker_quote = False
    for line in raw:
        if WORKER_QUOTE.match(line):
            skipping_worker_quote = True
            continue
        if skipping_worker_quote and line.startswith(">"):
            continue
        skipping_worker_quote = False
        cleaned.append(line)
    while cleaned and not cleaned[0].strip():
        cleaned.pop(0)
    while cleaned and (not cleaned[-1].strip() or cleaned[-1].strip() == "---"):
        cleaned.pop()
    return cleaned


def _preface(task_number: str, preamble: List[str]) -> List[str]:
    if not preamble:
        return []
    return [
        "> **From the plan header.** Its Global Constraints bind this task. The",
        "> rest is context for the whole plan, not work for this task: your",
        f"> requirements are the Task {task_number} section after the line of dashes.",
        "",
        *preamble,
        "",
        "---",
        "",
    ]


def _is_subtask(task_id: str, requested: str) -> bool:
    return (
        task_id != requested
        and task_id.startswith(requested)
        and len(task_id) > len(requested)
        and (task_id[len(requested)] == "." or task_id[len(requested)].isalpha())
    )


def extract_task(plan: Path, task_number: str) -> Tuple[List[str], List[str]]:
    lines = plan.read_text(encoding="utf-8").splitlines()
    scanned, fence = _scan_lines(lines)
    valid_tasks = [
        (index, level, task_id)
        for index, line, in_fence, level, task_id in scanned
        if not in_fence and level is not None and task_id is not None
    ]
    shaped = [
        line
        for index, line, in_fence, level, task_id in scanned
        if not in_fence and level is None and SHAPED_TASK_HEADING.match(line)
    ]
    messages: List[str] = []

    if not valid_tasks:
        if shaped and not (fence["in"] and fence["hidden"]):
            messages.append(
                'task-brief: no task headings found. Task headings must use the English word "Task" '
                '("### Task 1: ..."), even when the rest of the plan is in another language. '
                "Headings shaped like tasks:"
            )
            messages.extend(f"  {line}" for line in shaped[:5])
        return [], messages

    last_task_index = max(index for index, _, _ in valid_tasks)
    first_boundary = len(lines)
    for index, line, in_fence, level, task_id in scanned:
        if in_fence:
            continue
        if level is not None or GROUP_HEADING.match(line):
            first_boundary = index - 1
            break
    preamble = _preamble(lines, first_boundary)

    selected: List[str] = []
    in_task = False
    stopped = False
    task_level = 0
    task_start_index = 0
    emitted_preamble = False

    for index, line, in_fence, level, current_task_id in scanned:
        if in_fence:
            if in_task:
                selected.append(line)
            continue

        if level is not None and current_task_id is not None:
            subtask = in_task and level > task_level and _is_subtask(current_task_id, task_number)
            if not subtask:
                next_in_task = current_task_id == task_number
                if in_task and not next_in_task:
                    in_task = False
                if next_in_task and not in_task:
                    in_task = True
                    task_level = level
                    task_start_index = index
                    if not emitted_preamble:
                        selected.extend(_preface(task_number, preamble))
                        emitted_preamble = True
        elif in_task and task_start_index == last_task_index and GENERIC_HEADING.match(line):
            heading_level = len(GENERIC_HEADING.match(line).group(1))
            if heading_level <= task_level:
                messages.append(
                    f"task-brief: Task {task_number} is the plan's last task; its brief ends before "
                    f'the plan-level heading "{line}", and the plan from that heading on is in no brief'
                )
                in_task = False
                stopped = True

        if in_task:
            selected.append(line)
        if stopped:
            break

    if fence["in"] and fence["hidden"] and (in_task or stopped or not selected):
        where = f"the code fence opened at line {fence['line']} of {plan} never closes"
        message = (
            f"task-brief: {where}, so no Task heading after it can be seen; close that fence in the plan and rerun"
        )
        if in_task or stopped:
            raise ExtractionError(message, 4)
        messages.append(message)
    if fence["in"] and in_task:
        messages.append(
            f"task-brief: warning: the code fence opened at line {fence['line']} of {plan} never closes; "
            "it hides no Task heading, so this brief is complete"
        )

    return selected, messages


def _line_count(path: Path) -> int:
    return len(path.read_text(encoding="utf-8").splitlines())


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="mixed: extract task text; --check previews and --apply writes the brief"
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="validate and preview (default)")
    mode.add_argument("--apply", action="store_true", help="write the task brief")
    parser.add_argument("-C", dest="directory", help="run as if started in DIR")
    parser.add_argument("plan_file", nargs="?")
    parser.add_argument("task_number", nargs="?")
    parser.add_argument("out_file", nargs="?")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if not args.plan_file or not args.task_number:
        if args.apply:
            print("PLAN_FILE and TASK_NUMBER are required with --apply", file=sys.stderr)
            return 2
        print("No brief requested; --check requires PLAN_FILE and TASK_NUMBER for a preview.")
        return 0
    try:
        cwd = Path.cwd()
        if args.directory:
            cwd = Path(args.directory)
            if not cwd.is_dir():
                print(f"bad -C directory: {args.directory}", file=sys.stderr)
                return 2
            cwd = cwd.resolve()

        plan, repo_root, plan_exists = resolve_plan_reference(args.plan_file, cwd, require_exists=False)
        assert plan is not None

        if args.out_file:
            output = Path(args.out_file)
            if not output.is_absolute():
                output = cwd / output
            if not output.parent.is_dir():
                print(f"task-brief: output directory does not exist: {output.parent}", file=sys.stderr)
                return 2
        else:
            output = workspace_path(str(plan), cwd, args.apply) / f"task-{args.task_number}-brief.md"

        if not plan_exists:
            cached = workspace_path(str(plan), cwd, args.apply) / f"task-{args.task_number}-brief.md"
            if cached.is_file() and cached.stat().st_size > 0:
                print(f"task-brief: warning: {plan} not found; serving cached brief", file=sys.stderr)
                if args.out_file and output.resolve(strict=False) != cached.resolve(strict=False):
                    if args.apply:
                        atomic_write_text(output, cached.read_text(encoding="utf-8"))
                else:
                    output = cached
                if not args.apply:
                    print(f"would write {output}: {_line_count(cached)} lines")
                    return 0
                print(f"wrote {output}: {_line_count(cached)} lines")
                return 0
            print(f"no such plan file: {plan}", file=sys.stderr)
            return 2

        try:
            lines, messages = extract_task(plan, args.task_number)
        except ExtractionError as exc:
            print(str(exc), file=sys.stderr)
            return exc.code
        for message in messages:
            print(message, file=sys.stderr)
        if not lines:
            print(
                f"task {args.task_number} not found in {plan} (no heading matching 'Task {args.task_number}')",
                file=sys.stderr,
            )
            return 3
        if not args.apply:
            print(f"would write {output}: {len(lines)} lines")
            return 0
        atomic_write_text(output, "\n".join(lines) + "\n")
        print(f"wrote {output}: {len(lines)} lines")
        return 0
    except (FileNotFoundError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
