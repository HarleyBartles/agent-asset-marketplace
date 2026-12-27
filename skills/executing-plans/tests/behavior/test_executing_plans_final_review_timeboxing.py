from pathlib import Path


SKILL = Path(__file__).resolve().parents[2] / "SKILL.md"


def _norm(path: Path) -> str:
    if not path.is_file():
        return ""
    text = path.read_text(encoding="utf-8").lower().replace("`", "")
    return " ".join(text.split())


def _require(text: str, *fragments: str) -> None:
    for fragment in fragments:
        assert fragment in text, f"missing required fragment: {fragment}"


def test_executing_plans_final_review_states_budget_scope_and_partial_interpretation() -> None:
    text = _norm(SKILL)
    _require(text, "time_budget_minutes", "whole-branch", "partial coverage", "not mergeable")


def test_executing_plans_continuation_cap_and_residual_risk() -> None:
    text = _norm(SKILL)
    _require(text, "at most one", "coverage continuation", "complete combined coverage", "residual")
    _require(text, "before the fix pass", "late continuation findings")


def test_executing_plans_self_review_continuation_is_disclosed() -> None:
    text = _norm(SKILL)
    _require(text, "in-session continuation", "ledger", "final message", "author self-review")
    _require(text, "fresh-context independence")
