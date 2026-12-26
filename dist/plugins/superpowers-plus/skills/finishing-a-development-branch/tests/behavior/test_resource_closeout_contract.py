from pathlib import Path
import re


SKILL_ROOT = Path(__file__).resolve().parents[2]
SKILL = SKILL_ROOT / "SKILL.md"
CLOSEOUT_REFERENCE = SKILL_ROOT / "references" / "resource-closeout.md"


def _read(path: Path) -> str:
    if not path.is_file():
        return ""
    return path.read_text(encoding="utf-8")


def _normalized(path: Path) -> str:
    return " ".join(_read(path).lower().split())


def _normalized_text(text: str) -> str:
    return " ".join(text.lower().split())


def _markdown_section(text: str, heading: str) -> str:
    lines = text.splitlines(keepends=True)
    in_fence = False
    start = None
    level = 0
    for index, line in enumerate(lines):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        match = re.match(r"^(#+)\s+(.*?)\s*$", line)
        if match and match.group(2) == heading:
            start = index + 1
            level = len(match.group(1))
            break
    if start is None:
        return ""

    end = len(lines)
    for index in range(start, len(lines)):
        line = lines[index]
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        match = re.match(r"^(#+)\s+", line)
        if match and len(match.group(1)) <= level:
            end = index
            break
    return "".join(lines[start:end])


def test_closeout_is_a_distinct_step_before_workspace_cleanup() -> None:
    skill = _read(SKILL).lower()

    closeout_heading = "## step 6: close out session resources"
    workspace_heading = "## step 7: cleanup workspace"
    assert closeout_heading in skill
    assert workspace_heading in skill
    assert skill.index(closeout_heading) < skill.index(workspace_heading)
    assert "references/resource-closeout.md" in skill


def test_closeout_applies_to_pr_handoff_pause_integration_and_main_checkout() -> None:
    skill_text = _read(SKILL)
    option_two = _normalized_text(_markdown_section(skill_text, "Option 2: Push and Create PR"))
    closeout_step = _normalized_text(_markdown_section(skill_text, "Step 6: Close Out Session Resources"))
    reference = _normalized(CLOSEOUT_REFERENCE)
    combined = f"{option_two} {closeout_step} {reference}"

    assert "close out session resources" in option_two
    assert "pr handoff" in combined
    assert "after integration" in combined
    assert "pausing" in combined
    assert "main checkout" in combined
    assert "linked worktree" in combined


def test_closeout_requires_scoped_ownership_dependency_checks_and_retention_outcomes() -> None:
    reference = _normalized(CLOSEOUT_REFERENCE)

    for required in (
        "created or explicitly owns",
        "repository or platform ownership",
        "active requests",
        "processes",
        "tests",
        "owner",
        "specific purpose",
        "finite release or recheck trigger",
        "might be useful",
    ):
        assert required in reference


def test_closeout_separates_stopping_services_from_data_deletion_and_file_protection() -> None:
    skill = _normalized(SKILL)
    reference = _normalized(CLOSEOUT_REFERENCE)
    combined = f"{skill} {reference}"

    assert "stopping a service" in reference
    assert "deleting its data" in reference
    assert "preserve data" in reference
    assert "export" in reference and "evidence" in reference and "verify" in reference
    assert "worktree deletion" in combined
    assert "uncommitted files" in combined
    assert "idle" in combined and "container" in combined


def test_closeout_forbids_broad_pruning_and_unauthorized_cross_session_cleanup() -> None:
    combined = f"{_normalized(SKILL)} {_normalized(CLOSEOUT_REFERENCE)}"

    assert "another session" in combined
    assert "explicitly assigned and authorized" in combined
    assert "broad pruning" in combined
    assert "docker system prune" not in combined
    assert "docker prune" not in combined


def test_periodic_inventory_is_routed_without_gating_unrelated_branch_work() -> None:
    reference = _normalized(CLOSEOUT_REFERENCE)

    assert "cleanup-custody" in reference
    assert "periodic" in reference
    assert "not a prerequisite" in reference
    assert "unrelated branch work" in reference
    assert "another session's environment" in reference


def test_explicit_pause_has_closeout_only_path_independent_of_integration_menu() -> None:
    skill_text = _read(SKILL)
    skill = _normalized_text(skill_text)
    pause = _normalized_text(_markdown_section(skill_text, "Closeout-only pause"))

    assert pause
    assert skill.index("## closeout-only pause") < skill.index("## step 1: verify tests")
    assert "explicitly asks to pause" in pause
    assert "without integrating" in pause
    assert "do not present the integration menu" in pause
    assert "does not integrate" in pause
    assert "publish" in pause
    assert "retire" in pause
    assert "delete" in pause
    assert "discard" in pause
    assert "failing tests" in pause
    assert "incomplete work" in pause
    assert "do not block scoped closeout" in pause
    assert "active requests" in pause
    assert "processes" in pause
    assert "tests remain dependency checks" in pause
    assert "integration or finishing" in skill
