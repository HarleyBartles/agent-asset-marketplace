from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[2]
SKILL = SKILL_ROOT / "SKILL.md"
CODE_REVIEWER = SKILL_ROOT / "code-reviewer.md"
REVIEWER_PROMPT = SKILL_ROOT / "reviewer-prompt.md"


def _norm(path: Path) -> str:
    if not path.is_file():
        return ""
    text = path.read_text(encoding="utf-8").lower().replace("`", "")
    return " ".join(text.split())


def _require(text: str, *fragments: str) -> None:
    for fragment in fragments:
        assert fragment in text, f"missing required fragment: {fragment}"


def test_branch_diff_dispatch_inputs_include_scope_budget_and_continuation() -> None:
    text = _norm(SKILL)
    _require(text, "time_budget_minutes", "review_scope", "whole-branch", "prior", "continuation scope")


def test_templates_embed_reviewer_facing_timebox_and_coverage_contract() -> None:
    for path in (CODE_REVIEWER, REVIEWER_PROMPT):
        text = _norm(path)
        _require(
            text,
            "timeboxed whole-branch coverage",
            "review_scope",
            "time_budget_minutes",
            "prior_review_report_path",
            "continuation_scope",
            "start timestamp",
            "date +%s",
            "platform equivalent",
            "enforcement",
            "natural phase boundaries",
            "three to six",
            "75 percent",
            "hard budget",
            "### coverage",
            "pass type",
            "requested budget",
            "observed elapsed",
            "clock mechanism",
            "coverage state",
            "checks omitted because of budget",
            "recommended continuation scope",
        )


def test_templates_represent_partial_coverage_in_assessment() -> None:
    for path in (CODE_REVIEWER, REVIEWER_PROMPT):
        text = _norm(path)
        _require(text, "coverage:", "complete", "partial", "blocked", "ready to merge")
        _require(text, "partial coverage", "never", "complete")
        _require(text, "partial terminal", "take precedence")


def test_templates_represent_unbudgeted_focused_dispatch_without_fake_budget() -> None:
    for path in (CODE_REVIEWER, REVIEWER_PROMPT):
        text = _norm(path)
        _require(text, "unbudgeted", "ordinary focused", "positive integer")
        _require(text, "explicitly budgeted focused", "assigned scope")


def test_commit_range_template_does_not_authorize_self_continuation_passes() -> None:
    text = _norm(CODE_REVIEWER)
    assert "review it in passes yourself" not in text
    _require(text, "single review pass", "additional review passes", "recommended continuation scope")


def test_orchestrator_interprets_partial_and_caps_continuation() -> None:
    text = _norm(SKILL)
    _require(text, "partial", "not complete", "at most one", "fresh budget", "prior report")
    _require(text, "separate from fixing findings", "residual coverage risk")
    assert "escalate" in text


def test_templates_limit_continuation_to_whole_branch_dispatches() -> None:
    for path in (CODE_REVIEWER, REVIEWER_PROMPT):
        text = _norm(path)
        _require(
            text,
            "a continuation pass is valid only for a whole-branch continuation dispatch",
            "prior partial report path for a whole-branch continuation pass",
            "unreviewed files or diff sections and omitted checks for a whole-branch continuation pass",
        )
