from pathlib import Path
import re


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


def _norm_text(text: str) -> str:
    return " ".join(text.lower().replace("`", "").split())


def _norm(path: Path) -> str:
    if not path.is_file():
        return ""
    return _norm_text(path.read_text(encoding="utf-8"))


def _section(path: Path, heading: str) -> str:
    text = path.read_text(encoding="utf-8")
    marker = chr(10) + heading
    start = text.index(marker) + 1
    end = text.find(chr(10) + "## ", start + len(heading))
    return text[start:] if end == -1 else text[start:end]


def _require(text: str, *fragments: str) -> None:
    for fragment in fragments:
        assert fragment in text, f"missing required fragment: {fragment}"


def _applies_inputs(path: Path) -> set[str]:
    section = _section(path, "## Applies to")
    return {match.group(1) for line in section.splitlines() if (match := re.match(r"^\s*- `<([^>]+)>`", line))}


def _detailed_inputs(path: Path) -> set[str]:
    section = _section(path, "## Inputs the orchestrator must provide")
    inputs: set[str] = set()
    for line in section.splitlines():
        match = re.match(r"^\s*- `<([^>]+)>`", line)
        if not match:
            continue
        inputs.add(match.group(1))
        if match.group(1) == "base" and (branch := re.search(r"and `<([^>]+)>`", line)):
            inputs.add(branch.group(1))
    return inputs


def test_applies_to_inputs_match_detailed_input_contracts() -> None:
    for name in FOCUSED:
        path = ASSETS / f"{name}.md"
        applies = _applies_inputs(path)
        detailed = _detailed_inputs(path)
        assert detailed - applies == set(), f"{name} missing Applies-to inputs: {sorted(detailed - applies)}"
        assert applies - detailed == set(), f"{name} stale Applies-to inputs: {sorted(applies - detailed)}"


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


def test_terminal_grammar_is_authoritative_in_hard_contract_section() -> None:
    for name in FOCUSED:
        section = _norm_text(_section(ASSETS / f"{name}.md", "## Final response (hard contract)"))
        _require(
            section,
            f"{name}: clean",
            f"{name}: n issue(s)",
            f"{name}: partial - clean",
            f"{name}: partial - n issue(s)",
            f"{name}: blocked",
        )
        assert "or, if there are no findings:" not in section
        assert "otherwise, after report delivery" in section


def test_what_to_write_is_a_single_pointer_to_the_hard_contract() -> None:
    for name in FOCUSED:
        path = ASSETS / f"{name}.md"
        raw = path.read_text(encoding="utf-8")
        assert raw.count(chr(10) + "## What to write" + chr(10)) == 1
        section = _norm_text(_section(path, "## What to write"))
        _require(
            section,
            "when file-report delivery is required",
            "no file write is required",
            "follow that delivery contract",
            ". end with the applicable",
            "terminal form from ## final response (hard contract).",
        )
        assert "if the dispatching workflow explicitly supplies" not in section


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
            "when file-report delivery is required",
            "no file write is required",
            "follow that delivery contract",
        )
        assert "after write succeeds" not in text


def test_optional_and_mode_specific_inputs_are_explicit() -> None:
    for name in FOCUSED:
        text = _norm(ASSETS / f"{name}.md")
        _require(text, "<pr_description> (optional)")

    for name in GENERAL_LENS_ROLES:
        text = _norm(ASSETS / f"{name}.md")
        _require(text, "<scan_findings> (optional)", "<fix_diff_path> (mode-required)")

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


def test_dispatch_instructions_make_report_destination_mode_specific() -> None:
    for name in ("reviewer-fast", *GENERAL_LENS_ROLES):
        section = _norm_text(_section(ASSETS / f"{name}.md", "## How to dispatch this reviewer"))
        _require(
            section,
            "when file-report delivery is required",
            "<log_path>",
            "explicitly replaces file-report delivery",
        )


def test_general_lens_scoped_fix_mode_is_operable() -> None:
    for name in GENERAL_LENS_ROLES:
        text = _norm(ASSETS / f"{name}.md")
        _require(
            text,
            "<diff_path> (mode-required)",
            "<fix_diff_path> (mode-required)",
            "when <fix_diff_path> is provided, this is scoped fix re-review mode",
            "read <fix_diff_path>",
            "in branch-review mode, read <diff_path>",
            "scan only the fix diff and the immediately touched files or context",
            "do not read <diff_path> or scan the full branch in scoped fix re-review mode",
        )


def test_non_plan_lenses_do_not_reference_undefined_isolation_mode() -> None:
    for name in ("reviewer-scripts", "reviewer-security", "reviewer-simplicity", "reviewer-skills"):
        text = _norm(ASSETS / f"{name}.md")
        _require(text, "otherwise, use branch-review mode and read <diff_path>.")
        assert "branch-review or isolation mode" not in text


def test_reviewer_fast_status_check_respects_workflow_terminal_vocabulary() -> None:
    text = _norm(ASSETS / "reviewer-fast.md")
    _require(
        text,
        "default portable terminal forms",
        "<terminal_status_contract> (optional)",
        "workflow-supplied terminal-status contract",
        "this mechanical check is limited to default portable dispatches",
        "do not flag alternate workflow terminal vocabulary merely because it differs",
        "your report is then consumed",
    )
    assert "your report at <log_path>" not in text


def test_reviewer_fixes_mode_requiredness_is_operable() -> None:
    text = _norm(ASSETS / "reviewer-fixes.md")
    _require(
        text,
        "in general small review mode, if the prepared diff package is missing",
        "in fix re-review mode, absence of <diff_path> is valid",
        "missing or unreadable <original_finding>, <fix_diff_path>, or <full_diff_slice_path>",
        "<fix_diff_path> selects fix re-review mode",
        "if no fix or lens-aware inputs are supplied, this is general small review mode",
        "<lens> and <lens_checklist> are required as a set",
        "exactly one lens-aware input is supplied",
        "any fix re-review input without <fix_diff_path>",
        "missing required input",
    )


def test_reviewer_plans_preserves_isolation_mode_and_branch_diff_boundary() -> None:
    text = _norm(ASSETS / "reviewer-plans.md")
    _require(
        text,
        "<diff_path> (mode-required)",
        "plan/spec isolation mode",
        "when reviewing a branch diff",
        "required",
        "when reviewing a branch diff, if the prepared diff package is missing",
        "in plan/spec isolation mode or scoped fix re-review mode, absence of <diff_path> is valid",
        "in plan/spec isolation mode, at least one of <plan_path>, <spec_path>, or <roadmap_path> is required",
        "outside scoped fix re-review mode, a dispatch with neither <diff_path> nor any governing document "
        "is missing required input",
        "if <diff_path> is absent and <fix_diff_path> is not provided, this is plan/spec isolation mode",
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
    _require(
        fast,
        "cheap mechanical preflight",
        "not whole-branch evidence",
        "report clean only when the cheap mechanical scan covered the prepared diff",
        "the task must include <diff_path>",
        "when file-report delivery is required",
        "<pr_description> is optional",
    )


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
        "<fix_diff_path> is mode-required",
        "mode selection must be explicit",
        "half-supplied or contradictory mode inputs are blocked",
        "continuation inputs are supplied as a set",
        "no file write is required",
        "not a runtime dependency",
        "slice 2",
        "slice 3",
    )
