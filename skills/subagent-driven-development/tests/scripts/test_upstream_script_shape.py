from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[4]
SDD = ROOT / "skills/subagent-driven-development"
UPSTREAM_SHAPED = ("sdd-repo", "sdd-workspace", "task-brief", "review-package")


def _bash() -> str | None:
    git_bash = Path("C:/Program Files/Git/bin/bash.exe")
    if git_bash.is_file():
        return str(git_bash)
    return shutil.which("bash")


def _git(cwd: Path, *args: str) -> str:
    result = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True)
    return result.stdout.strip()


def _repo(tmp_path: Path) -> Path:
    repo = tmp_path / "script shape repo"
    repo.mkdir(parents=True)
    _git(repo, "init")
    _git(repo, "config", "user.email", "test@example.invalid")
    _git(repo, "config", "user.name", "Test User")
    (repo / "seed.txt").write_text("seed\n", encoding="utf-8")
    _git(repo, "add", "seed.txt")
    _git(repo, "commit", "-m", "seed")
    return repo


def _env() -> dict[str, str]:
    env = os.environ.copy()
    env.setdefault("PYTHON_EXECUTABLE", sys.executable)
    return env


def _run_script(script: str, cwd: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    bash = _bash()
    assert bash is not None
    result = subprocess.run(
        [bash, (SDD / "scripts" / script).as_posix(), *args],
        cwd=cwd,
        env=_env(),
        capture_output=True,
        text=True,
    )
    if check and result.returncode != 0:
        raise AssertionError(
            f"{script} failed ({result.returncode})\nstdout:\n{result.stdout}\nstderr:\n{result.stderr}"
        )
    return result


def test_upstream_shaped_sdd_scripts_exist_as_bash_entrypoints():
    scripts = SDD / "scripts"
    assert {path.name for path in scripts.iterdir() if path.is_file()} == {
        "resolve-runtime",
        *UPSTREAM_SHAPED,
    }
    for name in ("resolve-runtime", *UPSTREAM_SHAPED):
        text = (scripts / name).read_text(encoding="utf-8")
        assert text.startswith("#!/usr/bin/env bash\n")
        assert ".ps1" not in text
    for name in ("sdd-repo", "task-brief", "review-package"):
        assert "resolve-runtime" not in (scripts / name).read_text(encoding="utf-8")
    assert "subagent-workspace/scripts" in (scripts / "sdd-workspace").read_text(encoding="utf-8")


@pytest.mark.skipif(_bash() is None, reason="Git Bash/bash is unavailable")
def test_upstream_shaped_sdd_scripts_have_valid_bash_syntax():
    bash = _bash()
    assert bash is not None
    for name in ("resolve-runtime", *UPSTREAM_SHAPED):
        subprocess.run([bash, "-n", (SDD / "scripts" / name).as_posix()], check=True)


@pytest.mark.skipif(_bash() is None, reason="Git Bash/bash is unavailable")
def test_upstream_shaped_scripts_write_artifacts_to_off_repo_workspace(tmp_path: Path):
    repo = _repo(tmp_path)
    plan = repo / "plan.md"
    plan.write_text("# Plan\n\n### Task 1: One\nbody\n", encoding="utf-8")

    workspace = _run_script("sdd-workspace", repo, str(plan)).stdout.strip()
    normalized_workspace = workspace.replace("\\", "/")
    assert "_agent-scratch" in normalized_workspace
    assert ".superpowers/sdd" not in normalized_workspace

    brief = _run_script("task-brief", repo, str(plan), "1")
    assert "wrote " in brief.stdout
    brief_path = Path(brief.stdout.strip().split("wrote ", 1)[1].split(": ", 1)[0])
    assert "### Task 1" in brief_path.read_text(encoding="utf-8")
    assert "_agent-scratch" in str(brief_path).replace("\\", "/")

    base = _git(repo, "rev-parse", "HEAD")
    (repo / "seed.txt").write_text("seed\nchanged\n", encoding="utf-8")
    _git(repo, "add", "seed.txt")
    _git(repo, "commit", "-m", "change")
    head = _git(repo, "rev-parse", "HEAD")

    review = _run_script("review-package", repo, str(plan), base, head)
    assert "wrote " in review.stdout
    review_path = Path(review.stdout.strip().split("wrote ", 1)[1].split(": ", 1)[0])
    review_text = review_path.read_text(encoding="utf-8")
    assert "## Commits" in review_text
    assert "## Diff" in review_text
    assert "_agent-scratch" in str(review_path).replace("\\", "/")


@pytest.mark.skipif(_bash() is None, reason="Git Bash/bash is unavailable")
def test_upstream_shaped_scripts_preserve_minus_c_and_repo_contract(tmp_path: Path):
    repo = _repo(tmp_path)
    plan = repo / "plan.md"
    plan.write_text("# Plan\n\n### Task 1: One\nbody\n", encoding="utf-8")

    repo_result = _run_script("sdd-repo", repo, "--with-commit")
    assert repo_result.stdout.strip() == _git(repo, "rev-parse", "--show-toplevel")

    workspace = _run_script("sdd-workspace", ROOT, "-C", str(repo), plan.name).stdout.strip()
    assert "_agent-scratch" in workspace.replace("\\", "/")


@pytest.mark.skipif(_bash() is None, reason="Git Bash/bash is unavailable")
def test_upstream_shaped_scripts_resolve_their_own_directory_before_minus_c(tmp_path: Path):
    bash = _bash()
    assert bash is not None
    repo = _repo(tmp_path)
    plan = repo / "plan.md"
    plan.write_text("# Plan\n\n### Task 1: One\nbody\n", encoding="utf-8")

    result = subprocess.run(
        [bash, "skills/subagent-driven-development/scripts/sdd-workspace", "-C", str(repo), plan.name],
        cwd=ROOT,
        env=_env(),
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    assert "_agent-scratch" in result.stdout.replace("\\", "/")


@pytest.mark.skipif(_bash() is None, reason="Git Bash/bash is unavailable")
def test_sdd_repo_rejects_a_non_repository(tmp_path: Path):
    result = _run_script("sdd-repo", tmp_path, check=False)

    assert result.returncode == 2
    assert "must run from inside the git working tree" in result.stderr


@pytest.mark.skipif(_bash() is None, reason="Git Bash/bash is unavailable")
def test_sdd_repo_with_commit_rejects_a_repository_without_commits(tmp_path: Path):
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init")

    result = _run_script("sdd-repo", repo, "--with-commit", check=False)

    assert result.returncode == 2
    assert "at least one commit" in result.stderr


@pytest.mark.skipif(_bash() is None, reason="Git Bash/bash is unavailable")
def test_task_brief_rejects_a_missing_task_number(tmp_path: Path):
    repo = _repo(tmp_path)
    plan = repo / "plan.md"
    plan.write_text("# Plan\n\n### Task 1: One\nbody\n", encoding="utf-8")

    result = _run_script("task-brief", repo, str(plan), "2", check=False)

    assert result.returncode == 3
    assert "task 2 not found" in result.stderr


@pytest.mark.skipif(_bash() is None, reason="Git Bash/bash is unavailable")
def test_task_brief_serves_a_cached_brief_after_the_plan_is_deleted(tmp_path: Path):
    repo = _repo(tmp_path)
    plan = repo / "plan.md"
    plan.write_text("# Plan\n\n### Task 1: One\nbody\n", encoding="utf-8")
    first = _run_script("task-brief", repo, str(plan), "1")
    brief_path = Path(first.stdout.strip().split("wrote ", 1)[1].split(": ", 1)[0])

    plan.unlink()
    cached = _run_script("task-brief", repo, str(plan), "1")

    assert "serving cached brief" in cached.stderr
    assert "wrote " in cached.stdout
    assert "### Task 1" in brief_path.read_text(encoding="utf-8")


@pytest.mark.skipif(_bash() is None, reason="Git Bash/bash is unavailable")
def test_review_package_rejects_an_empty_commit_range(tmp_path: Path):
    repo = _repo(tmp_path)
    plan = repo / "plan.md"
    plan.write_text("# Plan\n\n### Task 1: One\nbody\n", encoding="utf-8")
    base = _git(repo, "rev-parse", "HEAD")

    result = _run_script("review-package", repo, str(plan), base, base, check=False)

    assert result.returncode == 3
    assert "empty commit range" in result.stderr


@pytest.mark.skipif(_bash() is None, reason="Git Bash/bash is unavailable")
def test_review_package_rejects_a_head_that_does_not_descend_from_base(tmp_path: Path):
    repo = _repo(tmp_path)
    plan = repo / "plan.md"
    plan.write_text("# Plan\n\n### Task 1: One\nbody\n", encoding="utf-8")
    original_branch = _git(repo, "rev-parse", "--abbrev-ref", "HEAD")

    _git(repo, "checkout", "-b", "side")
    (repo / "side.txt").write_text("side\n", encoding="utf-8")
    _git(repo, "add", "side.txt")
    _git(repo, "commit", "-m", "side")
    side_head = _git(repo, "rev-parse", "HEAD")

    _git(repo, "checkout", original_branch)
    (repo / "main.txt").write_text("main\n", encoding="utf-8")
    _git(repo, "add", "main.txt")
    _git(repo, "commit", "-m", "main")
    base = _git(repo, "rev-parse", "HEAD")

    result = _run_script("review-package", repo, str(plan), base, side_head, check=False)

    assert result.returncode == 3
    assert "HEAD is not a descendant of BASE" in result.stderr


@pytest.mark.skipif(
    sys.platform != "win32" or not Path("C:/Program Files/Git/bin/bash.exe").is_file(),
    reason="Git Bash is required for Windows interpreter fallback",
)
def test_runtime_resolution_falls_back_from_broken_python3_to_python(tmp_path: Path):
    bash = _bash()
    assert bash is not None
    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    (fake_bin / "python3").write_text("#!/usr/bin/env bash\nexit 9\n", encoding="utf-8")
    concrete_python = Path(sys.executable).as_posix()
    (fake_bin / "python").write_text(
        f'#!/usr/bin/env bash\nexec "{concrete_python}" "$@"\n',
        encoding="utf-8",
    )
    for path in (fake_bin / "python3", fake_bin / "python"):
        path.chmod(0o755)

    env = os.environ.copy()
    env.pop("PYTHON_EXECUTABLE", None)
    env["PATH"] = f"{fake_bin}{os.pathsep}{env['PATH']}"
    result = subprocess.run(
        [bash, (SDD / "scripts" / "resolve-runtime").as_posix()],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    assert Path(result.stdout.strip()).resolve() == Path(sys.executable).resolve()


@pytest.mark.skipif(
    sys.platform != "win32" or not Path("C:/Program Files/Git/bin/bash.exe").is_file(),
    reason="Git Bash is required for Windows launcher fallback",
)
def test_runtime_resolution_falls_back_to_the_py_launcher(tmp_path: Path):
    bash = _bash()
    assert bash is not None
    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    for name in ("python3", "python"):
        (fake_bin / name).write_text("#!/usr/bin/env bash\nexit 9\n", encoding="utf-8")
    concrete_python = Path(sys.executable).as_posix()
    (fake_bin / "py").write_text(
        f'#!/usr/bin/env bash\nif [ "$1" != "-3" ]; then exit 8; fi\nshift\nexec "{concrete_python}" "$@"\n',
        encoding="utf-8",
    )
    for script in fake_bin.iterdir():
        script.chmod(0o755)

    env = os.environ.copy()
    env.pop("PYTHON_EXECUTABLE", None)
    env["PATH"] = f"{fake_bin}{os.pathsep}{env['PATH']}"
    result = subprocess.run(
        [bash, (SDD / "scripts" / "resolve-runtime").as_posix()],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    assert Path(result.stdout.strip()).resolve() == Path(sys.executable).resolve()


@pytest.mark.skipif(_bash() is None, reason="Git Bash/bash is unavailable")
def test_runtime_resolution_rejects_a_non_python_override(tmp_path: Path):
    bash = _bash()
    assert bash is not None
    not_python = tmp_path / "not-python"
    not_python.write_text("#!/usr/bin/env bash\nexit 0\n", encoding="utf-8")
    not_python.chmod(0o755)

    env = os.environ.copy()
    env["PYTHON_EXECUTABLE"] = str(not_python)
    result = subprocess.run(
        [bash, (SDD / "scripts" / "resolve-runtime").as_posix()],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 1
    assert "not a Python 3 interpreter" in result.stderr


@pytest.mark.parametrize("operand", ["--help", "--apply", "--check"])
@pytest.mark.skipif(_bash() is None, reason="Git Bash/bash is unavailable")
def test_sdd_workspace_treats_option_looking_operand_as_a_plan(tmp_path: Path, operand: str):
    repo = _repo(tmp_path)
    result = _run_script("sdd-workspace", repo, operand, check=False)

    assert result.returncode == 2
    assert "no such plan file" in result.stderr
    assert "show this help message" not in result.stdout + result.stderr


@pytest.mark.skipif(_bash() is None, reason="Git Bash/bash is unavailable")
def test_sdd_workspace_rejects_a_bad_minus_c_directory(tmp_path: Path):
    result = _run_script(
        "sdd-workspace",
        tmp_path,
        "-C",
        str(tmp_path / "missing"),
        "plan.md",
        check=False,
    )

    assert result.returncode == 2
    assert "bad -C directory" in result.stderr
