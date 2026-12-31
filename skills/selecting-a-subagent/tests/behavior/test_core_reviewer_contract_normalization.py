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


def _section(path: Path, heading: str) -> str:
    text = path.read_text(encoding="utf-8")
    marker = chr(10) + heading
    start = text.index(marker) + 1
    end = text.find(chr(10) + "## ", start + len(heading))
    return text[start:] if end == -1 else text[start:end]


def _norm_text(text: str) -> str:
    return " ".join(text.lower().replace("`", "").split())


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


def test_core_reviewers_explicitly_label_diff_input_requiredness() -> None:
    _require(_norm(ASSETS / "reviewer.md"), "<diff_path> (required)")
    _require(_norm(ASSETS / "reviewer-strong.md"), "<diff_path> (mode-required)")


def test_core_reviewers_accept_workflow_report_destinations_without_losing_coverage_truth() -> None:
    for filename in ("reviewer.md", "reviewer-strong.md"):
        text = _norm(ASSETS / filename)
        _require(
            text,
            "workflow-owned report destination",
            "coverage truth",
            "not overridable",
            "cannot represent partial or blocked coverage",
            "portable partial or blocked terminal forms take precedence",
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


def test_continuation_inputs_are_required_as_a_set() -> None:
    for filename in ("reviewer.md", "reviewer-strong.md"):
        text = _norm(ASSETS / filename)
        _require(
            text,
            "continuation mode is selected only when",
            "supplied as a set",
            "fresh <time_budget_minutes> is required for continuation mode",
            "exactly one continuation input is supplied",
            "read <prior_review_report_path> before applying <continuation_scope>",
            "prior pass type",
            "continuation-of-continuation",
            "missing required input",
            "blocked",
        )


def test_general_reviewer_continuation_requires_whole_branch_scope() -> None:
    text = _norm(ASSETS / "reviewer.md")
    _require(
        text,
        "when this is a whole-branch continuation pass",
        "continuation mode is selected only when <review_scope> is whole-branch",
        "<prior_review_report_path> and <continuation_scope> are supplied as a set",
        "continuation inputs with an omitted or focused <review_scope> are contradictory mode inputs",
        "invalid continuation input",
        "reviewer: blocked",
    )


def test_contract_reference_limits_continuation_to_whole_branch_dispatches() -> None:
    reference = _norm(SKILL_ROOT / "references" / "portable-profile-contract.md")
    _require(
        reference,
        "for a whole-branch continuation pass",
        "valid only for reviewer and reviewer-strong in whole-branch continuation dispatches",
        "continuation inputs with an omitted or focused <review_scope> are contradictory mode inputs",
        "after a partial initial whole-branch pass",
        "supplied as a set in a whole-branch continuation dispatch",
    )


def test_replacement_report_delivery_is_operable_without_log_path() -> None:
    for filename in ("reviewer.md", "reviewer-strong.md"):
        text = _norm(ASSETS / filename)
        _require(
            text,
            "when file-report delivery is required",
            "if the workflow explicitly replaces file-report delivery",
            "no file write is required",
            "follow that delivery contract",
            "through the active report-delivery contract",
            "otherwise, after report delivery",
        )


def test_reviewer_strong_hard_contract_honors_workflow_and_blocked_semantics() -> None:
    section = _norm_text(_section(ASSETS / "reviewer-strong.md", "## Final response (hard contract)"))
    _require(
        section,
        "if the dispatching workflow explicitly supplies a different final-response contract",
        "delivery mechanics only",
        "one of these exact forms",
        "reviewer-strong: clean",
        "reviewer-strong: n issue(s)",
        "reviewer-strong: partial - clean",
        "reviewer-strong: partial - n issue(s)",
        "reviewer-strong: blocked",
        "required inputs or package/report prerequisites prevented meaningful review",
        "any additional text beyond the applicable workflow-supplied final-response contract",
        "or beyond the default contract when no workflow contract is supplied",
    )
    assert "in this exact form:" not in section
    assert "any additional text in your final response is a violation" not in section


def test_reviewer_strong_orders_continuation_prior_report_before_lens_logs() -> None:
    text = _norm(ASSETS / "reviewer-strong.md")
    _require(
        text,
        "in continuation mode, after reading and validating <prior_review_report_path>, read any supplied lens logs",
        "in all other modes, start by reading all provided review-log-*.md files",
    )


def test_reviewer_strong_scoped_fix_mode_is_operable() -> None:
    text = _norm(ASSETS / "reviewer-strong.md")
    _require(
        text,
        "<diff_path> (mode-required)",
        "<fix_diff_path> (mode-required)",
        "when <fix_diff_path> is provided, this is scoped fix re-review mode",
        "read <fix_diff_path>",
        "do not read <diff_path> or scan the full branch in scoped fix re-review mode",
    )


def test_reviewer_strong_scoped_fix_and_continuation_modes_are_exclusive() -> None:
    text = _norm(ASSETS / "reviewer-strong.md")
    _require(
        text,
        "continuation inputs are invalid in scoped fix re-review mode",
        "contradictory mode inputs",
        "blocked",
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
