from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[2]
SKILL = SKILL_ROOT / "SKILL.md"
FINAL_REVIEW = SKILL_ROOT / "references" / "final-review.md"


def _norm(path: Path) -> str:
    if not path.is_file():
        return ""
    text = path.read_text(encoding="utf-8").lower().replace("`", "")
    return " ".join(text.split())


def _require(text: str, *fragments: str) -> None:
    for fragment in fragments:
        assert fragment in text, f"missing required fragment: {fragment}"


def test_sdd_final_review_states_explicit_budget_and_whole_branch_scope() -> None:
    combined = f"{_norm(FINAL_REVIEW)} {_norm(SKILL)}"
    _require(combined, "time_budget_minutes", "10 minutes", "review_scope", "whole-branch")


def test_sdd_partial_review_is_not_clean_and_gets_one_coverage_continuation() -> None:
    text = _norm(FINAL_REVIEW)
    _require(text, "partial final review", "not clean", "at most one", "fresh budget", "prior report")
    _require(text, "unreviewed", "omitted checks", "citation")


def test_sdd_continuation_precedes_and_feeds_the_single_fix_wave() -> None:
    text = _norm(FINAL_REVIEW)
    _require(text, "does not consume or replace", "one fix subagent", "scoped fix re-review")
    _require(
        text,
        "before dispatching the one fix subagent wave",
        "late continuation findings",
        "complete combined coverage",
        "residual coverage risk",
    )
    assert "silently finishing" in text
