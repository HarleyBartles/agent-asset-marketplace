from __future__ import annotations

import re
from pathlib import Path


STANDARD = Path(__file__).resolve().parents[2] / "references" / "standard.md"


def _normalized() -> str:
    return re.sub(r"\s+", " ", STANDARD.read_text(encoding="utf-8")).lower()


def test_standard_separates_universal_candidate_invariants_from_local_depth_policy() -> None:
    text = _normalized()

    for invariant in (
        "exact candidate",
        "must not alter maintained candidate files",
        "exact-head hosted full validation",
        "missing requirements fail clearly",
        "cheapest to most expensive within the selected local lane",
        "exact focused repair and recheck commands",
        "agents do not skip the hook",
    ):
        assert invariant in text
    assert "local hook depth must be an explicit certified repository policy" in text
    assert "one complete validation gate with equivalent checks" not in text


def test_standard_describes_free_and_paid_ci_pairings_without_inferring_hook_depth() -> None:
    text = _normalized()

    assert "public/free-minute" in text
    assert "private/paid-minute" in text
    assert "fast-commit local profile may pair with guaranteed early hosted validation" in text
    assert "fuller local profile may protect scarce paid hosted minutes" in text
    assert "runner-spend timing" in text
    assert "do not automatically imply local hook depth" in text
    assert "base-changing edit invalidates earlier validation" in text
    assert "unfiltered all-branch push trigger" in text
