from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[2]
ASSETS = SKILL_ROOT / "assets"
REFERENCES = SKILL_ROOT / "references"

FOCUSED = (
    "reviewer-fast",
    "reviewer-fixes",
    "reviewer-plans",
    "reviewer-scripts",
    "reviewer-security",
    "reviewer-simplicity",
    "reviewer-skills",
)

GENERAL_LENS_ROLES = (
    "reviewer-plans",
    "reviewer-scripts",
    "reviewer-security",
    "reviewer-simplicity",
    "reviewer-skills",
)


def _norm(path: Path) -> str:
    if not path.is_file():
        return ""
    text = path.read_text(encoding="utf-8").lower().replace("`", "")
    return " ".join(text.split())


def _require(text: str, *fragments: str) -> None:
    for fragment in fragments:
        assert fragment in text, f"missing required fragment: {fragment}"


def test_focused_reviewers_share_terminal_grammar() -> None:
    for name in FOCUSED:
        text = _norm(ASSETS / f"{name}.md")
        _require(
            text,
            f"{name}: clean",
            f"{name}: n issue(s)",
            f"{name}: partial - clean",
            f"{name}: partial - n issue(s)",
            f"{name}: blocked",
            "complete review must never use the partial forms",
            "incomplete review must never use the complete forms",
        )


def test_focused_reviewers_have_no_automatic_wall_clock_budget_or_continuation_inputs() -> None:
    for name in FOCUSED:
        text = _norm(ASSETS / f"{name}.md")
        assert "<time_budget_minutes>" not in text
        assert "<prior_review_report_path>" not in text
        assert "<continuation_scope>" not in text
        _require(text, "do not invent unsupported continuation inputs")


def test_focused_reviewers_normalize_report_and_workflow_override_contract() -> None:
    for name in FOCUSED:
        text = _norm(ASSETS / f"{name}.md")
        _require(
            text,
            "required unless the dispatching workflow explicitly supplies",
            "workflow-owned report destination",
            "coverage truth",
            "not overridable",
            "write tool",
            "plain utf-8",
            "explicitly replaces file-report delivery",
        )


def test_optional_and_mode_specific_inputs_are_explicit() -> None:
    for name in FOCUSED:
        text = _norm(ASSETS / f"{name}.md")
        _require(text, "<pr_description> (optional)")

    for name in GENERAL_LENS_ROLES:
        text = _norm(ASSETS / f"{name}.md")
        _require(text, "<scan_findings> (optional)", "<fix_diff_path> (optional)")

    fast = _norm(ASSETS / "reviewer-fast.md")
    assert "<scan_findings>" not in fast
    assert "<fix_diff_path>" not in fast

    fixes = _norm(ASSETS / "reviewer-fixes.md")
    _require(
        fixes,
        "for a fix re-review",
        "<fix_diff_path>",
        "<full_diff_slice_path>",
        "for a lens-aware re-review",
        "<lens_checklist>",
        "mode-specific inputs are required only",
    )


def test_reviewer_plans_preserves_isolation_mode_and_branch_diff_boundary() -> None:
    text = _norm(ASSETS / "reviewer-plans.md")
    _require(
        text,
        "<diff_path> (optional)",
        "plan/spec isolation mode",
        "when reviewing a branch diff",
        "required",
    )


def test_missing_required_input_produces_blocked_coverage_report() -> None:
    for name in FOCUSED:
        text = _norm(ASSETS / f"{name}.md")
        _require(
            text,
            "blocked: <specific reason>",
            "## coverage",
            "coverage state: blocked",
            "nothing reviewed",
            "checks omitted because the package or input was unavailable",
        )


def test_partial_or_blocked_reports_disclose_unbudgeted_coverage() -> None:
    for name in FOCUSED:
        text = _norm(ASSETS / f"{name}.md")
        _require(
            text,
            "partial or blocked",
            "coverage state",
            "assigned scope",
            "reviewed files or diff sections",
            "unreviewed files or diff sections",
            "checks completed",
            "checks omitted or not reached",
            "reason coverage is incomplete",
            "recommended follow-up scope",
            "complete unbudgeted reports do not require this section",
        )


def test_missing_report_destination_is_blocked_not_invented() -> None:
    for name in FOCUSED:
        text = _norm(ASSETS / f"{name}.md")
        _require(
            text,
            "does not invent one",
            "no report destination",
            "blocked",
        )


def test_loop_breakers_are_preserved_as_hard_backstops() -> None:
    fast = _norm(ASSETS / "reviewer-fast.md")
    _require(fast, "25 total tool calls", "hard backstop", "evidence saturation")
    for name in FOCUSED:
        if name == "reviewer-fast":
            continue
        text = _norm(ASSETS / f"{name}.md")
        _require(text, "50 total tool calls", "hard backstop", "evidence saturation")


def test_clean_is_scoped_to_the_assigned_lens() -> None:
    for name in FOCUSED:
        text = _norm(ASSETS / f"{name}.md")
        _require(
            text,
            "clean means complete coverage of the assigned lens scope only",
            "interrupted coverage uses a partial terminal form",
        )
    fast = _norm(ASSETS / "reviewer-fast.md")
    _require(fast, "cheap mechanical preflight", "not whole-branch evidence")


def test_contract_reference_records_focused_reviewer_rules() -> None:
    text = _norm(REFERENCES / "portable-profile-contract.md")
    _require(
        text,
        "role-specific inputs remain role-specific",
        "workflow-owned report destination",
        "inputs required for the selected review mode",
        "partial terminal forms apply",
        "no wall-clock budget",
        "recommended follow-up scope",
        "clean means complete coverage",
        "assigned lens scope only",
        "workflow overrides control delivery mechanics only",
        "not a runtime dependency",
        "slice 2",
        "slice 3",
    )
