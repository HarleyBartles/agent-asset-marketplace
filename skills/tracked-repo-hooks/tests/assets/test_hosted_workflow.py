from __future__ import annotations

import os
from pathlib import Path
import shutil
import subprocess
from typing import Any

import pytest
import yaml

from workflow_expression import evaluate, interpolate, pull_request_context


ASSETS = Path(__file__).resolve().parents[2] / "assets" / "workflows"
LANES = (
    pytest.param("public", "github-actions-hosted-gate-public-free.yml", id="public-free"),
    pytest.param("private", "github-actions-hosted-gate-private-paid.yml", id="private-paid"),
)


def _workflow(filename: str) -> dict[str, Any]:
    return yaml.load((ASSETS / filename).read_text(encoding="utf-8"), Loader=yaml.BaseLoader)


def _isolated_env() -> dict[str, str]:
    root = Path(__file__).resolve().parents[4]
    inherited_git_variables = subprocess.check_output(
        ["git", "rev-parse", "--local-env-vars"], cwd=root, text=True
    ).splitlines()
    return {key: value for key, value in os.environ.items() if key not in inherited_git_variables}


def _runs(workflow: dict[str, Any], payload: dict[str, Any]) -> bool:
    return bool(evaluate(workflow["jobs"]["complete-gate"]["if"], payload))


def _concurrency_key(workflow: dict[str, Any], payload: dict[str, Any]) -> str:
    return interpolate(workflow["concurrency"]["group"], payload)


@pytest.mark.parametrize(("lane", "filename"), LANES)
def test_workflow_executes_the_tracked_gate_for_the_declared_commit(tmp_path: Path, lane: str, filename: str) -> None:
    workflow = _workflow(filename)
    jobs = workflow["jobs"]
    gate = jobs["complete-gate"]
    steps = gate["steps"]
    checkout = next(step for step in steps if step.get("uses", "").startswith("actions/checkout@"))
    hosted = next(step for step in steps if step.get("id") == "tracked-complete-gate")

    assert checkout["with"]["ref"] == "${{ github.event.pull_request.head.sha || github.sha }}"
    assert checkout["with"]["fetch-depth"] == "0"
    assert gate["env"]["COMMIT_SHA"] == "${{ github.event.pull_request.head.sha || github.sha }}"
    assert len([step for step in steps if step.get("uses", "").startswith("actions/checkout@")]) == 1

    repo = tmp_path / lane
    repo.mkdir()
    hook = repo / "githooks" / "pre-commit"
    hook.parent.mkdir()
    hook.write_text(
        '#!/usr/bin/env bash\nprintf \'%s\n%s\' "$1" "$2" > hook-arguments\n',
        encoding="utf-8",
    )
    hook.chmod(0o755)
    git = Path(shutil.which("git") or "git")
    git_bash = git.parent.parent / "bin" / "bash.exe" if os.name == "nt" else Path("bash")
    bash = str(git_bash if git_bash.is_file() else shutil.which("bash") or "bash")
    result = subprocess.run(
        [bash, "--noprofile", "--norc", "-e", "-o", "pipefail", "-c", hosted["run"]],
        cwd=repo,
        env={**_isolated_env(), "COMMIT_SHA": "candidate-sha"},
        text=True,
        capture_output=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert (repo / "hook-arguments").read_text(encoding="utf-8").splitlines() == ["--hosted", "candidate-sha"]


@pytest.mark.parametrize(("lane", "filename"), LANES)
def test_lane_pull_request_types_are_explicit(lane: str, filename: str) -> None:
    workflow = _workflow(filename)
    types = workflow["on"]["pull_request"]["types"]

    expected = ["opened", "reopened", "synchronize", "edited"]
    if lane == "private":
        expected.append("ready_for_review")
    assert types == expected
    assert "converted_to_draft" not in types


@pytest.mark.parametrize(("lane", "filename"), LANES)
def test_lane_push_trigger_is_scoped_to_a_protected_integration_branch(lane: str, filename: str) -> None:
    workflow = _workflow(filename)
    push = workflow["on"]["push"]

    assert isinstance(push, dict)
    assert push.get("branches") == ["main"]


def test_expression_evaluator_preserves_operator_like_text_as_data() -> None:
    context = pull_request_context(
        "edited",
        changes={"base": {"ref": {"from": "a||b  true"}}},
    )

    assert evaluate("github.event.changes.base.ref.from == 'a||b  true'", context) is True
    assert evaluate("'a||b  true' == github.event.changes.base.ref.from", context) is True
    assert evaluate("github.event.changes.base.ref.from != ''", context) is True
    assert interpolate("${{ github.event.changes.base.ref.from }}", context) == "a||b  true"


@pytest.mark.parametrize(("lane", "filename"), LANES)
def test_lane_filtering_matches_its_cost_policy(lane: str, filename: str) -> None:
    workflow = _workflow(filename)

    for action in ("opened", "reopened", "synchronize"):
        assert _runs(workflow, pull_request_context(action, draft=False)) is True, (lane, action)
        assert _runs(workflow, pull_request_context(action, draft=True)) is (lane == "public"), (lane, action)

    metadata_changes = (
        {"title": {"from": "old"}},
        {"body": {"from": "old"}},
        {"title": {"from": "old"}, "body": {"from": "old"}},
    )
    for changes in metadata_changes:
        assert _runs(workflow, pull_request_context("edited", changes=changes)) is False, (lane, changes)

    base_changes = {"base": {"ref": {"from": "release"}}}
    assert _runs(workflow, pull_request_context("edited", changes=base_changes)) is True
    assert _runs(workflow, pull_request_context("edited", draft=True, changes=base_changes)) is (lane == "public")
    assert _runs(workflow, pull_request_context("edited", draft=True, changes={"title": {"from": "old"}})) is False

    ready = pull_request_context("ready_for_review", draft=False)
    assert _runs(workflow, ready) is True


@pytest.mark.parametrize(("lane", "filename"), LANES)
def test_metadata_edit_concurrency_cannot_cancel_validation(lane: str, filename: str) -> None:
    workflow = _workflow(filename)
    normal = pull_request_context("synchronize", run_id=1001)
    metadata_edit = pull_request_context("edited", changes={"body": {"from": "old"}}, run_id=1002)
    base_retarget = pull_request_context(
        "edited",
        changes={"base": {"ref": {"from": "release"}}},
        run_id=1003,
    )
    ready = pull_request_context("ready_for_review", draft=False, run_id=1004)

    assert _concurrency_key(workflow, base_retarget) == _concurrency_key(workflow, normal)
    assert _concurrency_key(workflow, metadata_edit) != _concurrency_key(workflow, normal)
    if lane == "private":
        assert _concurrency_key(workflow, ready) == _concurrency_key(workflow, normal)
