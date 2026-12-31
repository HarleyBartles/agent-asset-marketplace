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


def test_focused_partial_is_not_treated_as_complete_or_continuable_by_default() -> None:
    text = _norm(SKILL)
    _require(
        text,
        "partial",
        "assigned scope",
        "not complete",
        "continuation inputs",
        "reviewer-strong",
        "do not invent",
        "unsupported continuation",
    )


def test_focused_clean_is_scoped_and_automatic_timeboxing_stays_limited() -> None:
    text = _norm(SKILL)
    _require(
        text,
        "focused lens clean",
        "assigned lens scope",
        "not whole-branch evidence",
        "automatic wall-clock budgeting remains limited",
        "review_scope=whole-branch",
        "slice 3",
    )


def test_focused_partial_has_explicit_orchestrator_options() -> None:
    text = _norm(SKILL)
    _require(
        text,
        "re-dispatch only under the owning workflow's normal rules",
        "accept documented residual coverage risk",
        "escalate",
        "reviewer and reviewer-strong",
    )


def test_continuation_inputs_are_whole_branch_only_for_core_reviewers() -> None:
    text = _norm(SKILL)
    _require(
        text,
        "only for whole-branch continuation dispatches",
        "must not dispatch continuation inputs for reviewer with an omitted or focused <review_scope>",
        "contradictory mode inputs",
        "blocked",
    )
