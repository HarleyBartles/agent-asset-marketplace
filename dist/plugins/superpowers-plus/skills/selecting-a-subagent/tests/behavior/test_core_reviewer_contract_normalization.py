from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[2]
ASSETS = SKILL_ROOT / "assets"


def _norm(path: Path) -> str:
    if not path.is_file():
        return ""
    text = path.read_text(encoding="utf-8").lower().replace("`", "")
    return " ".join(text.split())


def _require(text: str, *fragments: str) -> None:
    for fragment in fragments:
        assert fragment in text, f"missing required fragment: {fragment}"


def test_general_reviewer_uses_literal_reviewer_terminal_names() -> None:
    text = _norm(ASSETS / "reviewer.md")
    for form in (
        "reviewer: clean",
        "reviewer: n issue(s)",
        "reviewer: partial - clean",
        "reviewer: partial - n issue(s)",
        "reviewer: blocked",
    ):
        assert form in text
    assert "reviewer-reviewer" not in text


def test_core_reviewers_explicitly_label_required_diff_input() -> None:
    for filename in ("reviewer.md", "reviewer-strong.md"):
        text = _norm(ASSETS / filename)
        _require(text, "<diff_path> (required)")


def test_core_reviewers_accept_workflow_report_destinations_without_losing_coverage_truth() -> None:
    for filename in ("reviewer.md", "reviewer-strong.md"):
        text = _norm(ASSETS / filename)
        _require(
            text,
            "workflow-owned report destination",
            "coverage truth",
            "not overridable",
            "take precedence",
            "required unless the dispatching workflow explicitly supplies",
            "explicitly replaces file-report delivery",
        )


def test_core_reviewers_preserve_slice_one_timebox_and_continuation_contract() -> None:
    for filename in ("reviewer.md", "reviewer-strong.md"):
        text = _norm(ASSETS / filename)
        _require(
            text,
            "<time_budget_minutes>",
            "<prior_review_report_path>",
            "<continuation_scope>",
            "10 minutes",
            "whole-branch",
            "not automatically budgeted",
            "one scoped continuation",
            "fresh <time_budget_minutes>",
        )


def test_core_reviewers_use_missing_input_blocked_semantics() -> None:
    for filename in ("reviewer.md", "reviewer-strong.md"):
        text = _norm(ASSETS / filename)
        _require(
            text,
            "blocked: <specific reason>",
            "## coverage",
            "coverage state: blocked",
            "nothing reviewed",
            "checks omitted because the package or input was unavailable",
        )


def test_core_reviewers_reconcile_evidence_saturation_with_hard_backstop() -> None:
    for filename in ("reviewer.md", "reviewer-strong.md"):
        text = _norm(ASSETS / filename)
        _require(
            text,
            "evidence saturation",
            "hard backstop",
            "50 total tool calls",
        )
        assert "do not count tool calls" not in text
