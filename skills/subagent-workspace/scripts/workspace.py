#!/usr/bin/env python3
"""(mixed: resolve scratch custody; --check previews, --apply writes markers)"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Optional, Tuple


IDENTITY_FILE = ".plan-identity"


def _git(cwd: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=True,
    ).stdout.strip()


def _sanitize(value: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", value.strip()).strip("-.")
    return cleaned or "unnamed"


def _identity_segment(label: str, identity: str) -> str:
    digest = hashlib.sha256(os.path.normcase(identity).encode("utf-8")).hexdigest()[:8]
    return f"{_sanitize(label)}-{digest}"


def _atomic_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n", dir=path.parent, delete=False) as handle:
        handle.write(content)
        temporary = Path(handle.name)
    os.replace(temporary, path)


def atomic_write_text(path: Path, content: str) -> None:
    """Write a text file atomically after refusing unsafe output paths."""
    validate_output_file(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(temporary_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(content)
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()


def validate_output_file(path: Path) -> None:
    if path.is_dir():
        raise OSError(f"output path is a directory: {path}")
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise OSError(f"output path is a symlink or special file: {path}")


def _norm_identity(path: Path) -> str:
    return os.path.normcase(str(path))


def _same_identity(left: str, right: str) -> bool:
    return os.path.normcase(left) == os.path.normcase(right)


def resolve_plan_reference(
    plan_file: Optional[str], cwd: Path, require_exists: bool = True
) -> Tuple[Optional[Path], Path, bool]:
    repo_root = Path(_git(cwd, "rev-parse", "--show-toplevel"))
    if plan_file:
        raw = Path(plan_file)
        plan = raw if raw.is_absolute() else cwd / raw
        plan = plan.resolve(strict=False)
        plan_exists = plan.is_file()
        if require_exists and not plan_exists:
            raise FileNotFoundError(f"no such plan file: {plan}")
        return plan, repo_root, plan_exists
    return None, repo_root, False


def resolve_plan(plan_file: Optional[str], cwd: Path) -> Tuple[Optional[Path], Path]:
    plan, repo_root, _ = resolve_plan_reference(plan_file, cwd, require_exists=True)
    return plan, repo_root


def _claim_marker(marker: Path, identity: str) -> bool:
    if marker.exists():
        return _same_identity(marker.read_text(encoding="utf-8").strip(), identity)
    stage = marker.with_name(f".{marker.name}.{os.getpid()}")
    try:
        stage.write_text(identity, encoding="utf-8", newline="\n")
        try:
            os.link(stage, marker)
        except FileExistsError:
            pass
        except OSError:
            try:
                fd = os.open(marker, os.O_WRONLY | os.O_CREAT | os.O_EXCL)
            except FileExistsError:
                pass
            except OSError:
                return False
            else:
                with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
                    handle.write(identity)
        return marker.exists() and _same_identity(marker.read_text(encoding="utf-8").strip(), identity)
    finally:
        if stage.exists():
            stage.unlink()


def _workspace_candidates(stem: str, parent: str):
    yield stem
    parent_slug = _sanitize(parent)
    if parent_slug and parent_slug != stem:
        yield f"{stem}-{parent_slug}"
        for number in range(2, 101):
            yield f"{stem}-{parent_slug}-{number}"
    else:
        for number in range(2, 101):
            yield f"{stem}-{number}"


def workspace_path(plan_file: Optional[str], cwd: Path, apply: bool) -> Path:
    plan, repo_root, plan_exists = resolve_plan_reference(plan_file, cwd, require_exists=False)
    common_dir = Path(_git(repo_root, "rev-parse", "--git-common-dir"))
    if not common_dir.is_absolute():
        common_dir = (repo_root / common_dir).resolve()
    main_checkout = common_dir.parent
    scratch_parent = main_checkout.parent
    branch_name = _git(repo_root, "rev-parse", "--abbrev-ref", "HEAD")
    repo_name = _identity_segment(main_checkout.name, str(main_checkout.resolve()))
    branch = _identity_segment(branch_name, branch_name)
    workspace_root = scratch_parent / "_agent-scratch" / repo_name / branch

    legacy_roots = (
        scratch_parent / "_agent-scratch" / _sanitize(main_checkout.name) / _sanitize(branch_name),
        scratch_parent / "_agent-scratch" / _sanitize(branch_name),
    )
    if apply and not workspace_root.exists():
        for legacy_root in legacy_roots:
            if legacy_root.is_dir():
                workspace_root.parent.mkdir(parents=True, exist_ok=True)
                shutil.copytree(legacy_root, workspace_root)
                break

    if apply:
        workspace_root.mkdir(parents=True, exist_ok=True)
        workspace_identity = f"{repo_root.resolve()}\n{branch_name}"
        root_marker = workspace_root / ".workspace-identity"
        if root_marker.exists() and root_marker.read_text(encoding="utf-8").strip() != workspace_identity:
            raise RuntimeError(f"workspace root identity collision at {workspace_root}")
        if not root_marker.exists():
            _atomic_text(root_marker, workspace_identity)

    if plan is None:
        return workspace_root

    identity = str(plan)
    stem = _sanitize(plan.stem)
    existing_dirs = []
    if workspace_root.is_dir():
        existing_dirs = sorted(
            path
            for path in workspace_root.iterdir()
            if path.is_dir() and (path.name == stem or path.name.startswith(stem + "-"))
        )

    for path in existing_dirs:
        marker = path / IDENTITY_FILE
        if marker.is_file() and _same_identity(marker.read_text(encoding="utf-8").strip(), identity):
            return path

    if not plan_exists:
        raise FileNotFoundError(f"no such plan file: {plan}")

    parent_name = plan.parent.name
    for name in _workspace_candidates(stem, parent_name):
        candidate = workspace_root / name
        marker = candidate / IDENTITY_FILE
        if marker.exists():
            if _same_identity(marker.read_text(encoding="utf-8").strip(), identity):
                return candidate
            continue
        if candidate.exists() and not candidate.is_dir():
            continue
        if not apply:
            return candidate
        candidate.mkdir(parents=True, exist_ok=True)
        if _claim_marker(marker, identity):
            _atomic_text(workspace_root / "current-plan.txt", candidate.name)
            return candidate

    raise RuntimeError(f"workspace candidate collision for {plan}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="mixed: resolve scratch custody; --check previews and --apply writes markers"
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="resolve without writing (default)")
    mode.add_argument("--apply", action="store_true", help="create/adopt the workspace and markers")
    parser.add_argument("-C", dest="directory", help="run as if started in DIR")
    parser.add_argument("plan_file", nargs="?", help="optional implementation plan")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        cwd = Path.cwd()
        if args.directory:
            cwd = Path(args.directory)
            if not cwd.is_dir():
                print(f"bad -C directory: {args.directory}", file=sys.stderr)
                return 2
            cwd = cwd.resolve()
        print(workspace_path(args.plan_file, cwd, args.apply))
    except (FileNotFoundError, subprocess.CalledProcessError, RuntimeError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
