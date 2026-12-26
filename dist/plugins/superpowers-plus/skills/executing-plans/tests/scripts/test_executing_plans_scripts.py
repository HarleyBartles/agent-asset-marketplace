from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[4]
EXECUTING = ROOT / "skills/executing-plans"
SDD = ROOT / "skills/subagent-driven-development"


def _bash() -> str | None:
    git_bash = Path("C:/Program Files/Git/bin/bash.exe")
    if git_bash.is_file():
        return str(git_bash)
    return shutil.which("bash")


def _env() -> dict[str, str]:
    env = os.environ.copy()
    env.setdefault("PYTHON_EXECUTABLE", sys.executable)
    return env


def _git(cwd: Path, *args: str) -> str:
    result = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True)
    return result.stdout.strip()


def _repo_with_plan(tmp_path: Path, task_title: str = "One") -> tuple[Path, Path]:
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init")
    _git(repo, "config", "user.email", "test@example.invalid")
    _git(repo, "config", "user.name", "Test User")
    plan = repo / "plan.md"
    plan.write_text(f"### Task 1: {task_title}\n\nOne bounded task.\n", encoding="utf-8")
    _git(repo, "add", "plan.md")
    _git(repo, "commit", "-m", "seed")
    return repo, plan


def _run_executing(script: str, cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    bash = _bash()
    assert bash is not None
    return subprocess.run(
        [bash, (EXECUTING / "scripts" / script).as_posix(), *args],
        cwd=cwd,
        env=_env(),
        capture_output=True,
        text=True,
    )


def test_upstream_task_helpers_remain_bash_entrypoints_over_python_workspace_helpers():
    scripts = EXECUTING / "scripts"
    assert {path.name for path in scripts.iterdir() if path.is_file()} == {
        "task-done",
        "task-start",
    }
    for name in ("task-start", "task-done"):
        text = (scripts / name).read_text(encoding="utf-8")
        assert text.startswith("#!/usr/bin/env bash\n")
        assert "subagent-driven-development/scripts" in text
        assert "resolve-runtime" not in text
        assert "py -3" not in text
        assert ".ps1" not in text
    assert '"$sdd/task-brief"' in (scripts / "task-start").read_text(encoding="utf-8")
    assert '"$sdd/sdd-workspace"' in (scripts / "task-done").read_text(encoding="utf-8")


@pytest.mark.skipif(_bash() is None, reason="Git Bash/bash is unavailable")
def test_upstream_task_helpers_have_valid_bash_syntax():
    bash = _bash()
    assert bash is not None
    for name in ("task-start", "task-done"):
        subprocess.run([bash, "-n", (EXECUTING / "scripts" / name).as_posix()], check=True)


@pytest.mark.skipif(_bash() is None, reason="Git Bash/bash is unavailable")
def test_task_start_uses_explicit_python_for_workspace_resolution(tmp_path: Path):
    repo, plan = _repo_with_plan(tmp_path, "Explicit interpreter")

    env = _env()
    env["PYTHON_EXECUTABLE"] = sys.executable
    bash = _bash()
    assert bash is not None
    result = subprocess.run(
        [bash, (EXECUTING / "scripts" / "task-start").as_posix(), str(plan), "1"],
        cwd=repo,
        env=env,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    assert "brief:" in result.stdout
    assert "base:" in result.stdout


@pytest.mark.skipif(_bash() is None, reason="Git Bash/bash is unavailable")
def test_task_start_resolves_its_own_directory_before_minus_c(tmp_path: Path):
    repo, _plan = _repo_with_plan(tmp_path, "Relative script")

    bash = _bash()
    assert bash is not None
    result = subprocess.run(
        [bash, "skills/executing-plans/scripts/task-start", "-C", str(repo), "plan.md", "1"],
        cwd=ROOT,
        env=_env(),
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    assert "brief:" in result.stdout


@pytest.mark.skipif(_bash() is None, reason="Git Bash/bash is unavailable")
def test_task_done_records_a_silent_success(tmp_path: Path):
    repo, plan = _repo_with_plan(tmp_path, "Silent")
    base = _git(repo, "rev-parse", "HEAD")

    result = _run_executing(
        "task-done",
        repo,
        str(plan),
        "1",
        base,
        "--",
        sys.executable,
        "-c",
        "pass",
    )

    assert result.returncode == 0, result.stderr
    assert "exit 0 (no output), log: task-1-tests.log" in result.stdout

    bash = _bash()
    assert bash is not None
    workspace = subprocess.run(
        [bash, (SDD / "scripts" / "sdd-workspace").as_posix(), str(plan)],
        cwd=repo,
        env=_env(),
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    ledger = (Path(workspace) / "progress.md").read_text(encoding="utf-8")
    assert "Task 1: complete" in ledger
    assert "exit 0" in ledger


@pytest.mark.skipif(_bash() is None, reason="Git Bash/bash is unavailable")
def test_task_done_does_not_record_a_failed_verification(tmp_path: Path):
    repo, plan = _repo_with_plan(tmp_path, "Failing verification")
    base = _git(repo, "rev-parse", "HEAD")

    result = _run_executing(
        "task-done",
        repo,
        str(plan),
        "1",
        base,
        "--",
        sys.executable,
        "-c",
        "import sys; print('failed'); sys.exit(7)",
    )

    assert result.returncode == 7
    assert "Task 1 NOT recorded" in result.stderr

    bash = _bash()
    assert bash is not None
    workspace = subprocess.run(
        [bash, (SDD / "scripts" / "sdd-workspace").as_posix(), str(plan)],
        cwd=repo,
        env=_env(),
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    assert not (Path(workspace) / "progress.md").exists()
