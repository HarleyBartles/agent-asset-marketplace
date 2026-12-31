from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[2]
ASSETS = SKILL_ROOT / "assets"
REFERENCES = SKILL_ROOT / "references"


def _norm(path: Path) -> str:
    if not path.is_file():
        return ""
    text = path.read_text(encoding="utf-8").lower().replace("`", "")
    return " ".join(text.split())


def _require(text: str, *fragments: str) -> None:
    for fragment in fragments:
        assert fragment in text, f"missing required fragment: {fragment}"


def test_whole_branch_profiles_define_budget_inputs_and_activation() -> None:
    strong = _norm(ASSETS / "reviewer-strong.md")
    reviewer = _norm(ASSETS / "reviewer.md")
    for text in (strong, reviewer):
        _require(text, "<time_budget_minutes>", "positive integer", "10 minutes", "whole-branch")
    _require(reviewer, "<review_scope>", "whole-branch", "focused", "omission means focused", "never expands")
    _require(strong, "<fix_diff_path>", "not automatically budgeted", "scoped fix re-review")


def test_timebox_clock_exhaustion_and_coverage_contract() -> None:
    for path in (ASSETS / "reviewer-strong.md", ASSETS / "reviewer.md"):
        text = _norm(path)
        _require(
            text,
            "start timestamp",
            "before reading",
            "date +%s",
            "platform equivalent",
            "narrow exception",
            "enforcement was unavailable",
            "natural phase boundaries",
            "three to six",
            "75 percent",
            "hard budget",
            "## coverage",
            "pass type",
            "requested budget",
            "observed elapsed",
            "clock mechanism",
            "coverage state",
            "diff --git",
            "checks completed",
            "checks omitted because of budget",
            "recommended continuation scope",
            "explicitly budgeted focused",
            "fix-review pass",
            "for a complete pass",
            "use none for unreviewed",
            "any report whose coverage state is partial",
        )


def test_partial_terminal_grammar_is_distinct_and_complete_forms_are_preserved() -> None:
    expectations = {
        "reviewer-strong.md": "reviewer-strong",
        "reviewer.md": "reviewer",
    }
    for filename, name in expectations.items():
        text = _norm(ASSETS / filename)
        _require(text, f"{name}: clean", f"{name}: n issue(s)", f"{name}: partial - clean")
        _require(text, f"{name}: partial - n issue(s)", f"{name}: blocked", "never use the complete")
    strong = _norm(ASSETS / "reviewer-strong.md")
    _require(strong, "repeated whole-branch", "completed coverage")


def test_shared_contract_reviewer_fast_and_profiles_cover_literal_reviewer_partial_examples() -> None:
    reference = _norm(REFERENCES / "portable-profile-contract.md")
    fast = _norm(ASSETS / "reviewer-fast.md")
    for text in (reference, fast):
        _require(text, "reviewer: partial - clean", "reviewer: partial - n issue(s)")
        _require(text, "reviewer-strong: partial - clean", "reviewer-strong: partial - n issue(s)")
        assert "reviewer-reviewer" not in text


def test_continuation_inputs_and_single_coverage_continuation() -> None:
    for path in (ASSETS / "reviewer-strong.md", ASSETS / "reviewer.md", REFERENCES / "portable-profile-contract.md"):
        text = _norm(path)
        _require(
            text,
            "<prior_review_report_path>",
            "<continuation_scope>",
            "does not restart coverage from zero",
            "unless it disputes",
            "separate from fix re-review",
            "one scoped continuation",
        )
    for path in (ASSETS / "reviewer-strong.md", ASSETS / "reviewer.md"):
        _require(_norm(path), "fresh <time_budget_minutes>")
    _require(
        _norm(REFERENCES / "portable-profile-contract.md"),
        "read <prior_review_report_path> before applying <continuation_scope>",
        "continuation-of-continuation",
    )


def test_contract_reference_defines_replacement_delivery_terminal_default() -> None:
    reference = _norm(REFERENCES / "portable-profile-contract.md")
    _require(
        reference,
        "replacement of file-report delivery does not implicitly replace terminal vocabulary",
        "after replacement delivery",
        "implementer: done",
        "implementer-strong: blocked",
    )


def test_contract_reference_protects_blocked_coverage_truth() -> None:
    reference = _norm(REFERENCES / "portable-profile-contract.md")
    _require(
        reference,
        "cannot represent partial or blocked coverage",
        "portable partial or blocked terminal forms take precedence",
    )


def test_workflow_override_cannot_erase_coverage_truth() -> None:
    for path in (ASSETS / "reviewer-strong.md", ASSETS / "reviewer.md"):
        text = _norm(path)
        _require(text, "coverage truth", "not overridable", "take precedence")


def test_reviewer_blocked_output_has_a_workflow_report_destination() -> None:
    text = _norm(ASSETS / "reviewer.md")
    _require(text, "blocked", "workflow-supplied report destination")


def test_blocked_and_partial_report_write_steps_require_coverage() -> None:
    strong = _norm(ASSETS / "reviewer-strong.md")
    reviewer = _norm(ASSETS / "reviewer.md")
    _require(strong, "include ## coverage for every budgeted pass and for any partial or blocked outcome")
    _require(reviewer, "include ## coverage for every budgeted pass and for any partial or blocked outcome")
    for text in (strong, reviewer):
        _require(
            text,
            "blocked: <specific reason>",
            "coverage state: blocked",
            "nothing reviewed",
            "checks omitted because the package or input was unavailable",
        )


def test_reviewer_fast_accepts_blocked_and_partial_status_lines_without_budget() -> None:
    text = _norm(ASSETS / "reviewer-fast.md")
    _require(text, "blocked", "partial -", "legitimate terminal")
    assert "<time_budget_minutes>" not in text


def test_focused_lenses_do_not_receive_automatic_wall_clock_budgets() -> None:
    for name in (
        "reviewer-fixes",
        "reviewer-plans",
        "reviewer-scripts",
        "reviewer-security",
        "reviewer-simplicity",
        "reviewer-skills",
    ):
        text = _norm(ASSETS / f"{name}.md")
        assert "<time_budget_minutes>" not in text


def test_contract_reference_and_selector_explain_implemented_vs_target_state() -> None:
    reference = _norm(REFERENCES / "portable-profile-contract.md")
    selector = _norm(SKILL_ROOT / "SKILL.md")
    _require(reference, "maintainer", "orchestrator", "not a runtime include", "implemented", "target-state")
    assert "reviewer-fast" in reference and "wall-clock budget" in reference
    _require(
        selector,
        "portable-profile-contract.md",
        "time_budget_minutes",
        "review_scope",
        "partial terminal forms",
        "continuation",
    )
    _require(
        selector,
        "prior_review_report_path",
        "continuation_scope",
        "state the chosen",
        "even when",
        "does not authorize delegation",
    )
