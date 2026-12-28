from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import run  # noqa: E402


COMMIT_GATE_TARGETS = [
    "python-runtime",
    "normalize",
    "lint",
    "format",
    "validate-fast",
    "repo-standards-fast",
    "inventory",
    "marketplace",
    "tests-fast",
]

CI_TARGETS = [
    "python-runtime",
    "normalize",
    "lint",
    "format",
    "validate-fast",
    "repo-standards-fast",
    "inventory",
    "marketplace",
    "tests-fast",
    "validate-skill-scripts",
    "validate-tool-cli",
    "tests-integration",
    "tests-shipping",
]


def test_commit_gate_resolves_measured_fast_targets_in_order() -> None:
    assert run.resolve_targets(["commit-gate"]) == ["commit-gate"]
    assert run._resolve_commit_gate_deps() == COMMIT_GATE_TARGETS


def test_ci_expands_fast_lane_then_remaining_complete_gate_targets() -> None:
    assert run.resolve_targets(["ci"]) == ["ci"]
    assert run._resolve_ci_deps() == CI_TARGETS


def test_fast_validation_targets_split_expensive_tool_and_script_validation(monkeypatch) -> None:
    calls = []
    diff_checks = []

    def fake_run(command, ctx, *, env=None):
        calls.append(command)

    monkeypatch.setattr(run, "_run", fake_run)
    monkeypatch.setattr(run, "_git_diff_check", lambda ctx: diff_checks.append("git-diff-check"))
    ctx = run.Ctx(mode="check", base_ref=None, verbose=False)

    run.run_targets(["validate-fast"], ctx)

    assert [sys.executable, "tools/validate_authority_assets.py"] in calls
    assert [sys.executable, "tools/validate_agents_md.py"] in calls
    assert [sys.executable, "tools/validate_markdown_links.py", "--check"] in calls
    assert diff_checks == ["git-diff-check"]
    assert not any("validate_tool_cli.py" in command for command in calls)

    calls.clear()
    run.run_targets(["repo-standards-fast"], ctx)

    assert [sys.executable, "tools/check_agent_standards.py", "--check"] in calls
    assert not any("validate_skill_scripts.py" in command for command in calls)


def test_fast_and_integration_targets_invoke_pytest_lane_selection(monkeypatch) -> None:
    calls = []
    environments = []

    def fake_run(command, ctx, *, env=None):
        calls.append(command)
        environments.append(env)

    monkeypatch.setattr(run, "_run", fake_run)
    monkeypatch.setenv("REPO_STANDARDS_STAGED_SNAPSHOT", "1")
    monkeypatch.setenv("REPO_STANDARDS_HOSTED_COMMIT", "hosted-sha")
    ctx = run.Ctx(mode="check", base_ref=None, verbose=False)

    run.run_targets(["tests-fast"], ctx)
    run.run_targets(["tests-integration"], ctx)

    assert calls == [
        [sys.executable, "-m", "pytest", "-q", "tests/build", "tests/repository", "-m", "not integration"],
        [sys.executable, "-m", "pytest", "-q", "tests/build", "tests/repository", "-m", "integration"],
    ]
    assert len(environments) == 2
    for environment in environments:
        assert environment is not None
        assert "REPO_STANDARDS_STAGED_SNAPSHOT" not in environment
        assert "REPO_STANDARDS_HOSTED_COMMIT" not in environment


def test_run_steps_report_ordered_target_durations(capsys) -> None:
    def successful_step(ctx) -> None:
        return None

    def failing_step(ctx) -> None:
        raise run.ValidationFailure("intentional timing failure")

    success_task = run.Task(check=(successful_step,))
    failure_task = run.Task(check=(failing_step,))
    ctx = run.Ctx(mode="check", base_ref=None, verbose=False)

    run._run_steps("timed-success", success_task, success_task.check, ctx)
    with pytest.raises(run.RunnerError):
        run._run_steps("timed-failure", failure_task, failure_task.check, ctx)

    lines = capsys.readouterr().out.splitlines()
    success_start = next(
        (line for line in lines if line.startswith("[tools/run] === timed-success (check) start ")), None
    )
    success_end = next((line for line in lines if line.startswith("[tools/run] --- timed-success (check) end ")), None)
    failure_end = next((line for line in lines if line.startswith("[tools/run] --- timed-failure (check) end ")), None)
    assert success_start is not None
    assert success_end is not None
    assert failure_end is not None
    assert lines.index(success_start) < lines.index(success_end)
    assert re.search(r"start \d{4}-\d{2}-\d{2}T.*(?:Z|[+]00:00)$", success_start)
    assert re.search(r"elapsed \d+\.\d{3}s$", success_end)
    assert re.search(r"failed after \d+\.\d{3}s$", failure_end)
