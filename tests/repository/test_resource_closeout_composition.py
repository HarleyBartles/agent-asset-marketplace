from pathlib import Path
import re


REPO_ROOT = Path(__file__).resolve().parents[2]
CLEANUP_CUSTODY = REPO_ROOT / "skills" / "cleanup-custody" / "SKILL.md"


def _normalized(text: str) -> str:
    return " ".join(text.lower().split())


def _markdown_section(text: str, heading: str) -> str:
    pattern = rf"^## {re.escape(heading)}[ \t]*$(?P<body>.*?)(?=^##[ \t]+|\Z)"
    match = re.search(pattern, text, flags=re.MULTILINE | re.DOTALL)
    return match.group("body") if match else ""


def test_cleanup_custody_owns_periodic_runtime_inventory_contract() -> None:
    inventory = _normalized(
        _markdown_section(CLEANUP_CUSTODY.read_text(encoding="utf-8"), "Runtime-resource inventory")
    )

    assert inventory
    for required in (
        "verified ownership",
        "current dependency",
        "evidence value",
        "retention trigger",
        "not a prerequisite",
        "unrelated branch work",
        "explicit assignment and authorization",
        "another session's resources",
        "broad pruning is not scoped cleanup",
    ):
        assert required in inventory
