"""Exercise the real Marketplace workflow conditions against pull_request payload shapes."""

from __future__ import annotations

import importlib.util
import re
from pathlib import Path
from typing import Any

import yaml


ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github" / "workflows" / "marketplace-validation.yml"
HELPER = ROOT / "skills" / "tracked-repo-hooks" / "tests" / "assets" / "workflow_expression.py"

spec = importlib.util.spec_from_file_location("workflow_expression", HELPER)
assert spec is not None and spec.loader is not None
workflow_expression = importlib.util.module_from_spec(spec)
spec.loader.exec_module(workflow_expression)


def _workflow() -> dict[str, Any]:
    return yaml.load(WORKFLOW.read_text(encoding="utf-8"), Loader=yaml.BaseLoader)


def _job() -> dict[str, Any]:
    return _workflow()["jobs"]["marketplace-validation"]


def _runs(payload: dict[str, Any]) -> bool:
    return bool(workflow_expression.evaluate(_job()["if"], payload))


def _concurrency_key(payload: dict[str, Any]) -> str:
    return workflow_expression.interpolate(_workflow()["concurrency"]["group"], payload)


def _event(action: str, **kwargs: Any) -> dict[str, Any]:
    return workflow_expression.pull_request_context(action, **kwargs)


def test_public_lane_pull_request_types_and_displayed_context() -> None:
    workflow = _workflow()

    assert workflow["on"]["pull_request"]["types"] == ["opened", "reopened", "synchronize", "edited"]
    assert "ready_for_review" not in workflow["on"]["pull_request"]["types"]
    assert "converted_to_draft" not in workflow["on"]["pull_request"]["types"]
    assert _job()["name"] == "marketplace-validation"


def test_draft_and_ready_open_reopen_and_synchronize_run_validation() -> None:
    for action in ("opened", "reopened", "synchronize"):
        for draft in (False, True):
            assert _runs(_event(action, draft=draft)) is True, (action, draft)


def test_title_and_body_only_edits_skip_before_runner_allocation() -> None:
    metadata_changes = (
        {"title": {"from": "old"}},
        {"body": {"from": "old"}},
        {"title": {"from": "old"}, "body": {"from": "old"}},
    )
    for changes in metadata_changes:
        assert _runs(_event("edited", changes=changes)) is False, changes
        assert _runs(_event("edited", draft=True, changes=changes)) is False, changes


def test_base_retargets_run_including_draft_retargets() -> None:
    changes = {"base": {"ref": {"from": "release"}, "sha": {"from": "base-sha"}}}
    for draft in (False, True):
        assert _runs(_event("edited", draft=draft, changes=changes)) is True, draft


def test_token_like_branch_names_remain_expression_data() -> None:
    changes = {"base": {"ref": {"from": "__workflow_value_5__"}}}

    assert _runs(_event("edited", changes=changes)) is True


def test_push_and_workflow_dispatch_run_validation() -> None:
    for event_name in ("push", "workflow_dispatch"):
        assert _runs(_event("", event_name=event_name)) is True, event_name


def test_non_pull_request_concurrency_uses_ref_fallback() -> None:
    for event_name in ("push", "workflow_dispatch"):
        assert (
            _concurrency_key(_event("", event_name=event_name)) == "marketplace-validation-refs/heads/main-validation"
        ), event_name


def test_metadata_edit_concurrency_cannot_cancel_validation() -> None:
    normal = _event("synchronize", run_id=1001)
    metadata_edit = _event("edited", changes={"body": {"from": "old"}}, run_id=1002)
    base_retarget = _event(
        "edited",
        changes={"base": {"ref": {"from": "release"}}},
        run_id=1003,
    )

    assert _concurrency_key(base_retarget) == _concurrency_key(normal)
    assert _concurrency_key(metadata_edit) != _concurrency_key(normal)
    assert re.fullmatch(r"marketplace-validation-42-\d+", _concurrency_key(metadata_edit))
    assert _concurrency_key(normal) == "marketplace-validation-42-validation"
