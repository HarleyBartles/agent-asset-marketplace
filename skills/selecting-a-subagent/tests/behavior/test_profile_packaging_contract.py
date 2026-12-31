from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[2]
DOC_PATHS = (
    SKILL_ROOT / "SKILL.md",
    SKILL_ROOT / "references" / "devin-desktop-profile.md",
    SKILL_ROOT / "references" / "vendor-profile-packaging.md",
)


def _norm(path: Path) -> str:
    text = path.read_text(encoding="utf-8").lower().replace("`", "")
    return " ".join(text.split())


def _combined() -> str:
    return " ".join(_norm(path) for path in DOC_PATHS)


def _require(text: str, *fragments: str) -> None:
    for fragment in fragments:
        assert fragment in text, f"missing required fragment: {fragment}"


def test_first_party_portable_user_global_lane_is_explicit() -> None:
    text = _combined()
    _require(
        text,
        "skills/selecting-a-subagent/assets/",
        "copied into generated plugin output",
        "install_profiles.py --apply",
        "python3",
        "py -3",
        "macos/linux",
        "windows",
        "user-global devin desktop agents directory",
        "machine-global downstream state",
        "rather than branch-scoped state",
        "--target",
        "isolated scratch installs",
    )


def test_restart_and_unmerged_candidate_dogfooding_boundaries_are_explicit() -> None:
    text = _combined()
    _require(
        text,
        "restart the ide",
        "changed installed profiles",
        "unmerged candidate profiles",
        "deliberate human choice",
        "affects other sessions",
        "requires restart",
    )


def test_override_repo_local_and_vendor_custody_lanes_are_distinct() -> None:
    text = _combined()
    _require(
        text,
        ".devin/agents/",
        "user-managed override custody",
        "not created or modified by the installer",
        ".agents/agents/reviewer-<lens>.md",
        "repo-local or plugin-local custody",
        "reviewer-marketplace.md is not installed by the portable installer",
        "consumer-owned lane distinct from user-global portable installation",
        "portable installer neither stages nor installs",
        "third-party vendor profiles",
        "assets/profiles/",
        "separate deployment lane",
    )


def test_installer_guidance_does_not_route_repo_local_staging_through_user_installer() -> None:
    text = _combined()
    forbidden = (
        "use --target to install to a different directory, such as a consumer repository's .agents/agents/ directory"
    )
    assert forbidden not in text


def test_orchestration_guidance_is_mode_and_delivery_aware() -> None:
    text = _combined()
    _require(
        text,
        "branch review requires a prepared <diff_path>",
        "scoped fix re-review uses <fix_diff_path> rather than <diff_path>",
        "plan/spec isolation may omit <diff_path>",
        "when file-report delivery is required",
        "workflow-owned report destination",
        "explicitly replaces file-report delivery",
    )
    assert "reviewer dispatches must pass a prepared <diff_path>" not in text
    assert "for reviewers this includes the prepared <diff_path> and required <log_path>" not in text


def test_selector_states_continuation_dispatch_contract() -> None:
    text = _norm(SKILL_ROOT / "SKILL.md")
    _require(
        text,
        "<prior_review_report_path> and <continuation_scope> are required together",
        "fresh <time_budget_minutes> is required",
        "whole-branch continuation dispatches",
        "continuation inputs with an omitted or focused <review_scope> are contradictory mode inputs",
        "must block",
        "one scoped continuation",
        "continuation-of-continuation is outside that cap",
        "read the prior report before applying the continuation scope",
    )


def test_portable_docs_do_not_copy_repo_specific_runtime_sync_command() -> None:
    for path in DOC_PATHS:
        text = _norm(path)
        assert "tools/run.py runtime-agents --apply" not in text
