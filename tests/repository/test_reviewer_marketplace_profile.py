from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / ".agents" / "agents" / "reviewer-marketplace.md"
PORTABLE_ASSETS = ROOT / "skills" / "selecting-a-subagent" / "assets"
INSTALLER = ROOT / "skills" / "selecting-a-subagent" / "scripts" / "install_profiles.py"


def _norm(path: Path) -> str:
    if not path.is_file():
        return ""
    text = path.read_text(encoding="utf-8").lower().replace("`", "")
    return " ".join(text.split())


def _require(text: str, *fragments: str) -> None:
    for fragment in fragments:
        assert fragment in text, f"missing required fragment: {fragment}"


def test_marketplace_lens_preserves_scope_and_checklist_cues() -> None:
    text = _norm(PROFILE)
    _require(
        text,
        "dist/**",
        "tools/new_plugin.py",
        "tools/run.py",
        "bundle-manifest.json",
        "generated marketplace metadata hygiene",
        "--check vs --apply semantics",
    )


def test_marketplace_lens_uses_normalized_terminal_grammar() -> None:
    text = _norm(PROFILE)
    _require(
        text,
        "reviewer-marketplace: clean",
        "reviewer-marketplace: n issue(s)",
        "reviewer-marketplace: partial - clean",
        "reviewer-marketplace: partial - n issue(s)",
        "reviewer-marketplace: blocked",
        "complete review must never use the partial forms",
        "incomplete review must never use the complete forms",
    )


def test_marketplace_lens_labels_inputs_and_workflow_override_boundary() -> None:
    text = _norm(PROFILE)
    _require(
        text,
        "<diff_path> (required)",
        "<pr_description> (optional)",
        "<scan_findings> (optional)",
        "<fix_diff_path> (optional)",
        "required unless the dispatching workflow explicitly supplies",
        "workflow-owned report destination",
        "explicitly replaces file-report delivery",
        "coverage truth",
        "not overridable",
    )


def test_marketplace_lens_requires_unbudgeted_coverage_disclosure() -> None:
    text = _norm(PROFILE)
    _require(
        text,
        "partial or blocked",
        "## coverage",
        "coverage state",
        "assigned scope",
        "reviewed files or diff sections",
        "unreviewed files or diff sections",
        "checks completed",
        "checks omitted or not reached",
        "reason coverage is incomplete",
        "recommended follow-up scope",
        "complete unbudgeted reports do not require this section",
        "clean means complete coverage of the assigned lens scope only",
    )


def test_marketplace_lens_has_no_timebox_or_continuation_inputs() -> None:
    text = _norm(PROFILE)
    assert "<time_budget_minutes>" not in text
    assert "<prior_review_report_path>" not in text
    assert "<continuation_scope>" not in text
    _require(text, "do not invent unsupported continuation inputs")


def test_marketplace_lens_is_repo_local_not_portable_installed() -> None:
    assert not (PORTABLE_ASSETS / "reviewer-marketplace.md").exists()
    installer = INSTALLER.read_text(encoding="utf-8")
    assert '"reviewer-marketplace.md"' in installer or "'reviewer-marketplace.md'" in installer
    assert "excluded" in installer
