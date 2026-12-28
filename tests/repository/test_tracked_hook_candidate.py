from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest


pytestmark = pytest.mark.integration

ROOT = Path(__file__).resolve().parents[2]
HOOK = ROOT / "githooks" / "pre-commit"
ADAPTER = ROOT / "tools" / "hook_gate_adapter.sh"
CONTRACT = ROOT / ".agents" / "contracts" / "repo-standards-commands.json"


def _env(**overrides: str) -> dict[str, str]:
    env = os.environ.copy()
    for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
        env.pop(name, None)
    env.update(overrides)
    return env


def _git(repo: Path, *args: str, env: dict[str, str] | None = None) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        text=True,
        capture_output=True,
        check=False,
        env=env or _env(),
    )
    assert result.returncode == 0, result.stdout + result.stderr
    return result.stdout.strip()


def _run_hook(repo: Path, env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    if os.name == "nt":
        git = Path(shutil.which("git") or "git")
        bash = next(
            (parent / "bin" / "bash.exe" for parent in git.parents if (parent / "bin" / "bash.exe").is_file()),
            Path(shutil.which("bash") or "bash"),
        )
    else:
        bash = Path(shutil.which("bash") or "bash")
    return subprocess.run(
        [str(bash), "githooks/pre-commit"],
        cwd=repo,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )


def _setup_repo(tmp_path: Path, *, reject: bool = False) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "--quiet")
    _git(repo, "config", "user.name", "Hook Test")
    _git(repo, "config", "user.email", "hook-test@example.invalid")
    _git(repo, "config", "core.autocrlf", "false")
    (repo / "selected.txt").write_text("base selected\n", encoding="utf-8")
    (repo / "unrelated.txt").write_text("base unrelated\n", encoding="utf-8")
    (repo / ".gitignore").write_text("build/\n", encoding="utf-8")
    if reject:
        (repo / "reject-gate.txt").write_text("reject\n", encoding="utf-8")
    tools = repo / "tools"
    tools.mkdir()
    shutil.copyfile(ADAPTER, tools / "hook_gate_adapter.sh")
    (tools / "run.py").write_text(
        "import os, subprocess, sys\n"
        "from pathlib import Path\n"
        "mode = os.environ.get('REPO_STANDARDS_GATE_MODE')\n"
        "expected = {'local': ['commit-gate', '--check'], 'hosted': ['ci', '--check']}.get(mode)\n"
        "if sys.argv[1:] != expected:\n"
        "    raise SystemExit(2)\n"
        "targets = os.environ.get('HOOK_GATE_TARGETS')\n"
        "if targets:\n"
        "    invocation = mode + ':' + ' '.join(sys.argv[1:]) + '\\n'\n"
        "    with open(targets, 'a', encoding='utf-8') as stream: stream.write(invocation)\n"
        "root = Path.cwd()\n"
        "trace = os.environ.get('HOOK_GATE_TRACE')\n"
        "if trace:\n"
        "    tree = subprocess.check_output(['git', 'write-tree'], text=True).strip()\n"
        "    with open(trace, 'a', encoding='utf-8') as stream: stream.write(tree + '\\n')\n"
        "head_trace = os.environ.get('HOOK_GATE_HEADS')\n"
        "if head_trace:\n"
        "    head = subprocess.run(['git', 'rev-parse', '--verify', 'HEAD'], text=True, capture_output=True)\n"
        "    observed_head = head.stdout.strip() if head.returncode == 0 else 'unborn'\n"
        "    with open(head_trace, 'a', encoding='utf-8') as stream: stream.write(observed_head + '\\n')\n"
        "if (root / 'mutate-gate.txt').exists():\n"
        "    (root / 'selected.txt').write_text('corruption\\n', encoding='utf-8')\n"
        "    subprocess.run(['git', 'add', '--', 'selected.txt'], check=True)\n"
        "    print('candidate mutation detected by gate adapter', file=sys.stderr)\n"
        "    raise SystemExit(17 if (root / 'reject-gate.txt').exists() else 0)\n"
        "if (root / 'reject-gate.txt').exists():\n"
        "    print('cheap repository check failed', file=sys.stderr)\n"
        "    print('Repair: py -3.12 tools/run.py format --apply --files selected.txt', file=sys.stderr)\n"
        "    print('Recheck: py -3.12 tools/run.py format --check --files selected.txt', file=sys.stderr)\n"
        "    raise SystemExit(17)\n"
        "if (root / 'build-gate.txt').exists():\n"
        "    (root / 'build').mkdir(exist_ok=True)\n"
        "    (root / 'build' / 'report.txt').write_text('disposable output\\n', encoding='utf-8')\n"
        "expensive = os.environ.get('HOOK_GATE_EXPENSIVE')\n"
        "if expensive:\n"
        "    with open(expensive, 'a', encoding='utf-8') as stream: stream.write('started\\n')\n",
        encoding="utf-8",
    )
    contracts = repo / ".agents" / "contracts"
    contracts.mkdir(parents=True)
    shutil.copyfile(CONTRACT, contracts / "repo-standards-commands.json")
    hooks = repo / "githooks"
    hooks.mkdir()
    shutil.copyfile(HOOK, hooks / "pre-commit")
    if os.name != "nt":
        (hooks / "pre-commit").chmod(0o755)
    _git(repo, "add", ".")
    _git(repo, "commit", "--quiet", "-m", "fixture base")
    _git(repo, "config", "core.hooksPath", "githooks")
    return repo


def test_path_limited_commit_checks_the_temporary_candidate_and_preserves_separate_staged_work(tmp_path: Path) -> None:
    repo = _setup_repo(tmp_path)
    observations = tmp_path / "observed trees.txt"
    expensive = tmp_path / "expensive marker.txt"
    env = _env(HOOK_GATE_TRACE=str(observations), HOOK_GATE_EXPENSIVE=str(expensive))
    (repo / "unrelated.txt").write_text("separately staged\n", encoding="utf-8")
    _git(repo, "add", "unrelated.txt", env=env)
    (repo / "selected.txt").write_text("path-limited candidate\n", encoding="utf-8")

    result = subprocess.run(
        ["git", "commit", "--only", "-m", "commit selected path", "--", "selected.txt"],
        cwd=repo,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )

    assert result.returncode == 0, result.stdout + result.stderr
    committed_tree = _git(repo, "rev-parse", "HEAD^{tree}")
    assert observations.read_text(encoding="utf-8").splitlines() == [committed_tree]
    assert _git(repo, "show", "HEAD:selected.txt") == "path-limited candidate"
    assert _git(repo, "show", "HEAD:unrelated.txt") == "base unrelated"
    assert _git(repo, "show", ":unrelated.txt") == "separately staged"
    assert expensive.read_text(encoding="utf-8").splitlines() == ["started"]


def test_hosted_parent_selection_uses_first_parent_for_merge_commits(tmp_path: Path) -> None:
    repo = _setup_repo(tmp_path)
    observed_heads = tmp_path / "observed heads.txt"
    env = _env(HOOK_GATE_HEADS=str(observed_heads))

    (repo / "selected.txt").write_text("ordinary candidate\n", encoding="utf-8")
    _git(repo, "add", "selected.txt", env=env)
    _git(repo, "-c", "core.hooksPath=/dev/null", "commit", "--quiet", "-m", "ordinary candidate", env=env)
    ordinary = _git(repo, "rev-parse", "HEAD", env=env)
    ordinary_parent = _git(repo, "rev-parse", ordinary + "^1", env=env)
    _git(repo, "checkout", "--quiet", "--detach", ordinary, env=env)
    ordinary_host_env = env.copy()
    ordinary_host_env["REPO_STANDARDS_HOSTED_COMMIT"] = ordinary
    ordinary_result = _run_hook(repo, ordinary_host_env)

    assert ordinary_result.returncode == 0, ordinary_result.stdout + ordinary_result.stderr

    _git(repo, "checkout", "--quiet", "-b", "side", ordinary, env=env)
    (repo / "unrelated.txt").write_text("side change\n", encoding="utf-8")
    _git(repo, "add", "unrelated.txt", env=env)
    _git(repo, "-c", "core.hooksPath=/dev/null", "commit", "--quiet", "-m", "side change", env=env)
    _git(repo, "checkout", "--quiet", "--detach", ordinary, env=env)
    _git(repo, "-c", "core.hooksPath=/dev/null", "merge", "--no-ff", "side", "-m", "merge side", env=env)
    merge = _git(repo, "rev-parse", "HEAD", env=env)
    merge_first_parent = _git(repo, "rev-parse", merge + "^1", env=env)
    _git(repo, "checkout", "--quiet", "--detach", merge, env=env)
    merge_host_env = env.copy()
    merge_host_env["REPO_STANDARDS_HOSTED_COMMIT"] = merge
    merge_result = _run_hook(repo, merge_host_env)

    assert merge_result.returncode == 0, merge_result.stdout + merge_result.stderr
    assert "cannot set candidate validation parent" not in merge_result.stderr
    assert observed_heads.read_text(encoding="utf-8").splitlines() == [ordinary_parent, merge_first_parent]


def test_hosted_root_commit_uses_unborn_validation_parent(tmp_path: Path) -> None:
    repo = _setup_repo(tmp_path)
    observed_heads = tmp_path / "root observed heads.txt"
    env = _env(HOOK_GATE_HEADS=str(observed_heads))
    root = _git(repo, "rev-parse", "HEAD", env=env)
    _git(repo, "checkout", "--quiet", "--detach", root, env=env)
    host_env = env.copy()
    host_env["REPO_STANDARDS_HOSTED_COMMIT"] = root

    result = _run_hook(repo, host_env)

    assert result.returncode == 0, result.stdout + result.stderr
    assert observed_heads.read_text(encoding="utf-8").splitlines() == ["unborn"]


def test_local_and_hosted_gates_fail_fast_on_the_same_candidate(tmp_path: Path) -> None:
    repo = _setup_repo(tmp_path, reject=True)
    observations = tmp_path / "observed candidate trees.txt"
    expensive = tmp_path / "expensive marker.txt"
    env = _env(HOOK_GATE_TRACE=str(observations), HOOK_GATE_EXPENSIVE=str(expensive))
    (repo / "candidate.txt").write_text("candidate content\n", encoding="utf-8")
    _git(repo, "add", "candidate.txt", env=env)
    candidate_tree = _git(repo, "write-tree", env=env)

    local = _run_hook(repo, env)

    assert local.returncode == 17, local.stdout + local.stderr
    assert "cheap repository check failed" in local.stderr
    assert "Repair: py -3.12 tools/run.py format --apply --files selected.txt" in local.stderr
    assert "Recheck: py -3.12 tools/run.py format --check --files selected.txt" in local.stderr
    assert _git(repo, "write-tree") == candidate_tree
    assert _git(repo, "show", ":candidate.txt") == "candidate content"
    assert observations.read_text(encoding="utf-8").splitlines() == [candidate_tree]
    assert not expensive.exists()

    _git(repo, "-c", "core.hooksPath=/dev/null", "commit", "--quiet", "-m", "record rejected candidate", env=env)
    head = _git(repo, "rev-parse", "HEAD", env=env)
    _git(repo, "checkout", "--quiet", "--detach", head, env=env)
    hosted_env = _env(**{**env, "REPO_STANDARDS_HOSTED_COMMIT": head})
    hosted = _run_hook(repo, hosted_env)

    assert hosted.returncode == 17, hosted.stdout + hosted.stderr
    assert "cheap repository check failed" in hosted.stderr
    assert observations.read_text(encoding="utf-8").splitlines() == [candidate_tree, candidate_tree]
    assert not expensive.exists()


@pytest.mark.parametrize("reject", [False, True])
def test_candidate_owned_bus_mutations_cannot_change_author_state(tmp_path: Path, reject: bool) -> None:
    repo = _setup_repo(tmp_path, reject=reject)
    ignored = repo / ".cache" / "protected ignored.txt"
    (repo / ".git" / "info" / "exclude").write_text(".cache/\n", encoding="utf-8")
    ignored.parent.mkdir()
    ignored.write_text("keep ignored bytes", encoding="utf-8")
    untracked = repo / "untracked file.txt"
    untracked.write_text("keep untracked bytes", encoding="utf-8")
    selected = repo / "selected.txt"
    selected.write_text("staged candidate\n", encoding="utf-8")
    (repo / "mutate-gate.txt").write_text("mutate\n", encoding="utf-8")
    _git(repo, "add", "selected.txt", "mutate-gate.txt")
    candidate_tree = _git(repo, "write-tree")
    selected.write_text("unstaged author repair\n", encoding="utf-8")
    scratch = tmp_path / "_agent-scratch" / "repo"
    hook_env = _env(HOOK_GATE_TRACE=str(tmp_path / "mutations.txt"))
    result = _run_hook(repo, hook_env)

    assert result.returncode == (17 if reject else 1), result.stdout + result.stderr
    assert "changed the candidate index" in result.stderr.lower()
    assert _git(repo, "write-tree") == candidate_tree
    assert _git(repo, "show", ":selected.txt") == "staged candidate"
    assert selected.read_text(encoding="utf-8") == "unstaged author repair\n"
    assert untracked.read_text(encoding="utf-8") == "keep untracked bytes"
    assert ignored.read_text(encoding="utf-8") == "keep ignored bytes"
    assert list(scratch.iterdir()) == []


def test_root_hook_allows_disposable_ignored_build_output(tmp_path: Path) -> None:
    repo = _setup_repo(tmp_path)
    (repo / "build-gate.txt").write_text("run build\n", encoding="utf-8")
    _git(repo, "add", "build-gate.txt")
    before_tree = _git(repo, "write-tree")

    result = _run_hook(repo, _env())

    assert result.returncode == 0, result.stdout + result.stderr
    assert _git(repo, "write-tree") == before_tree
    assert not (repo / "build/report.txt").exists()


def test_staged_bus_script_is_used_instead_of_unstaged_replacement(tmp_path: Path) -> None:
    repo = _setup_repo(tmp_path)
    observed = tmp_path / "script version.txt"
    staged_script = (
        "import os\n"
        "with open(os.environ['HOOK_SCRIPT_VERSION'], 'a', encoding='utf-8') as stream: stream.write('staged\\n')\n"
    )
    unstaged_script = staged_script.replace("write('staged", "write('unstaged")
    script = repo / "tools" / "run.py"
    script.write_text(staged_script, encoding="utf-8")
    _git(repo, "add", "tools/run.py")
    script.write_text(unstaged_script, encoding="utf-8")
    env = _env(HOOK_SCRIPT_VERSION=str(observed))

    result = subprocess.run(
        ["git", "commit", "-m", "use staged bus"],
        cwd=repo,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )

    assert result.returncode == 0, result.stdout + result.stderr
    assert observed.read_text(encoding="utf-8").splitlines() == ["staged"]
    assert _git(repo, "status", "--short") == "M tools/run.py"


def test_adapter_selects_python312_when_only_side_by_side_command_is_valid(tmp_path: Path) -> None:
    repo = _setup_repo(tmp_path)
    bin_dir = tmp_path / "python-bin"
    bin_dir.mkdir()
    actual_python = Path(sys.executable).as_posix()

    def write_command(name: str, text: str) -> None:
        command = bin_dir / name
        command.write_text(text, encoding="utf-8", newline="\n")
        command.chmod(0o755)

    unsupported = "#!/usr/bin/env bash\nexit 1\n"
    write_command("py", unsupported)
    write_command("python3", unsupported)
    write_command("python", unsupported)
    write_command("python3.12", f'#!/usr/bin/env bash\nexec "{actual_python}" "$@"\n')
    (repo / "candidate.txt").write_text("side-by-side python candidate\n", encoding="utf-8")
    _git(repo, "add", "candidate.txt")
    env = _env(PATH=str(bin_dir) + os.pathsep + os.environ.get("PATH", ""))

    result = _run_hook(repo, env)

    assert result.returncode == 0, result.stdout + result.stderr


def test_local_hook_selects_commit_gate_and_hosted_hook_selects_ci(tmp_path: Path) -> None:
    repo = _setup_repo(tmp_path)
    targets = tmp_path / "targets.txt"
    (repo / "candidate.txt").write_text("lane candidate\n", encoding="utf-8")
    _git(repo, "add", "candidate.txt")
    env = _env(HOOK_GATE_TARGETS=str(targets))

    local = _run_hook(repo, env)

    assert local.returncode == 0, local.stdout + local.stderr
    assert targets.read_text(encoding="utf-8").splitlines() == ["local:commit-gate --check"]

    _git(repo, "-c", "core.hooksPath=/dev/null", "commit", "--quiet", "-m", "record lane candidate", env=env)
    head = _git(repo, "rev-parse", "HEAD", env=env)
    _git(repo, "checkout", "--quiet", "--detach", head, env=env)
    hosted_env = _env(**{**env, "REPO_STANDARDS_HOSTED_COMMIT": head})

    hosted = _run_hook(repo, hosted_env)

    assert hosted.returncode == 0, hosted.stdout + hosted.stderr
    assert targets.read_text(encoding="utf-8").splitlines() == [
        "local:commit-gate --check",
        "hosted:ci --check",
    ]


def test_hook_timing_output_distinguishes_candidate_setup_and_gate_execution(tmp_path: Path) -> None:
    repo = _setup_repo(tmp_path)
    (repo / "candidate.txt").write_text("timing candidate\n", encoding="utf-8")
    _git(repo, "add", "candidate.txt")

    timed = _run_hook(repo, _env(REPO_HOOK_TIMING="1"))

    assert timed.returncode == 0, timed.stdout + timed.stderr
    output = timed.stdout + timed.stderr
    stages = [
        "candidate-tree",
        "candidate-materialized",
        "gate-started",
        "gate-finished",
        "mutation-check-finished",
    ]
    positions = []
    for stage in stages:
        position = output.find(f"[pre-commit timing] {stage}")
        assert position >= 0, output
        positions.append(position)
    assert positions == sorted(positions)

    untimed = _run_hook(repo, _env())

    assert untimed.returncode == 0, untimed.stdout + untimed.stderr
    assert "[pre-commit timing]" not in untimed.stdout + untimed.stderr


@pytest.mark.parametrize("candidate_change", ["adapter-deletion", "invalid-contract"])
def test_staged_adapter_and_contract_changes_fail_closed_without_using_worktree_replacements(
    tmp_path: Path, candidate_change: str
) -> None:
    repo = _setup_repo(tmp_path)
    adapter = repo / "tools" / "hook_gate_adapter.sh"
    declaration = repo / ".agents" / "contracts" / "repo-standards-commands.json"
    trace = tmp_path / "staged contract trace.txt"

    if candidate_change == "adapter-deletion":
        adapter.unlink()
        _git(repo, "add", "tools/hook_gate_adapter.sh")
        adapter.write_text("run_repository_check_gate() { return 0; }\n", encoding="utf-8")
    else:
        declaration.write_text(
            '{"local-check":[["@python","tools/run.py","commit-gate","--apply"]],'
            '"hosted-check":[["@python","tools/run.py","ci","--check"]]}\n',
            encoding="utf-8",
        )
        _git(repo, "add", ".agents/contracts/repo-standards-commands.json")
        declaration.write_text(
            '{"local-check":[["@python","tools/run.py","commit-gate","--check"]],'
            '"hosted-check":[["@python","tools/run.py","ci","--check"]]}\n',
            encoding="utf-8",
        )
    candidate_tree = _git(repo, "write-tree")

    result = _run_hook(repo, _env(HOOK_GATE_TRACE=str(trace)))

    assert result.returncode == 2, result.stdout + result.stderr
    assert (
        "adapter" in result.stderr.lower()
        if candidate_change == "adapter-deletion"
        else "check must be exactly" in result.stderr
    )
    assert not trace.exists()
    assert _git(repo, "write-tree") == candidate_tree
    if candidate_change == "adapter-deletion":
        assert adapter.read_text(encoding="utf-8") == "run_repository_check_gate() { return 0; }\n"
        assert _git(repo, "ls-files", "--stage", "--", "tools/hook_gate_adapter.sh") == ""
    else:
        assert "--check" in declaration.read_text(encoding="utf-8")
        assert "--apply" in _git(repo, "show", ":.agents/contracts/repo-standards-commands.json")
