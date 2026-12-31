from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[2]
ASSETS = SKILL_ROOT / "assets"
IMPLEMENTERS = ("implementer", "implementer-strong")


def _norm(path: Path) -> str:
    if not path.is_file():
        return ""
    text = path.read_text(encoding="utf-8").lower().replace("`", "")
    return " ".join(text.split())


def _require(text: str, *fragments: str) -> None:
    for fragment in fragments:
        assert fragment in text, f"missing required fragment: {fragment}"


def test_implementers_use_done_or_blocked_not_partial() -> None:
    for name in IMPLEMENTERS:
        text = _norm(ASSETS / f"{name}.md")
        _require(text, f"{name}: done", f"{name}: blocked")
        assert f"{name}: partial" not in text


def test_implementers_preserve_validation_truth_under_workflow_override() -> None:
    for name in IMPLEMENTERS:
        text = _norm(ASSETS / f"{name}.md")
        _require(
            text,
            "workflow-owned report",
            "validation",
            "tdd evidence",
            "not overridable",
            "delivery mechanics only",
        )


def test_implementer_input_classes_are_explicit_without_rigid_placeholders() -> None:
    for name in IMPLEMENTERS:
        text = _norm(ASSETS / f"{name}.md")
        _require(
            text,
            "task scope is required",
            "relevant file paths",
            "validation commands",
            "plan or review context",
            "needed for safe completion",
            "missing inputs that prevent safe completion are a blocked condition",
            "role-generic",
        )


def test_implementer_log_path_accepts_workflow_report_destination_or_replacement() -> None:
    for name in IMPLEMENTERS:
        text = _norm(ASSETS / f"{name}.md")
        _require(
            text,
            "required unless the dispatching workflow explicitly supplies",
            "workflow-owned report destination",
            "explicitly replaces file-report delivery",
        )


def test_implementer_replacement_report_delivery_is_operable_without_log_path() -> None:
    for name in IMPLEMENTERS:
        text = _norm(ASSETS / f"{name}.md")
        _require(
            text,
            "when file-report delivery is required",
            "if the workflow explicitly replaces file-report delivery",
            "no file write is required",
            "follow that delivery contract",
            "after replacement delivery, follow an explicit workflow-supplied status",
        )


def test_implementers_have_stagnation_stop_without_tool_call_budget() -> None:
    for name in IMPLEMENTERS:
        text = _norm(ASSETS / f"{name}.md")
        _require(
            text,
            "stagnation stop",
            "repeated equivalent validation failures",
            "no new hypothesis",
            "out-of-scope mutation",
            "completed work",
            "remaining work",
            "validation state",
        )
        assert "tool-call budget" not in text
        assert "total tool calls" not in text
