from pathlib import Path


DIVERGENCE = (
    Path(__file__).resolve().parents[2]
    / "src/plugin-definitions/superpowers-plus/files/references/upstream-divergence.md"
)


def _normalized() -> str:
    return " ".join(DIVERGENCE.read_text(encoding="utf-8").lower().split())


def test_timeboxed_whole_branch_review_is_recorded_as_intentional_divergence() -> None:
    text = _normalized()
    assert "timebox" in text or "timeboxed" in text
    assert "whole-branch" in text
    assert "partial coverage" in text
    assert "continuation" in text
    assert "requesting-code-review" in text
    assert "subagent-driven-development" in text
    assert "executing-plans" in text
