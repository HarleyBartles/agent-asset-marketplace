from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / ".agents" / "agents" / "reviewer-marketplace.md"
PORTABLE_ASSETS = ROOT / "skills" / "selecting-a-subagent" / "assets"
INSTALLER = ROOT / "skills" / "selecting-a-subagent" / "scripts" / "install_profiles.py"


def _norm_text(text: str) -> str:
    return " ".join(text.lower().replace("`", "").split())


def _norm(path: Path) -> str:
    if not path.is_file():
        return ""
    return _norm_text(path.read_text(encoding="utf-8"))


def _section(path: Path, heading: str) -> str:
    text = path.read_text(encoding="utf-8")
    marker = chr(10) + heading
    start = text.index(marker) + 1
    end = text.find(chr(10) + "## ", start + len(heading))
    return text[start:] if end == -1 else text[start:end]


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


def test_marketplace_terminal_grammar_is_authoritative_in_hard_contract_section() -> None:
    section = _norm_text(_section(PROFILE, "## Final response (hard contract)"))
    _require(
        section,
        "reviewer-marketplace: clean",
        "reviewer-marketplace: n issue(s)",
        "reviewer-marketplace: partial - clean",
        "reviewer-marketplace: partial - n issue(s)",
        "reviewer-marketplace: blocked",
    )
    assert "or, if there are no findings:" not in section


def test_marketplace_what_to_write_is_a_single_pointer_to_the_hard_contract() -> None:
    raw = PROFILE.read_text(encoding="utf-8")
    assert raw.count(chr(10) + "## What to write" + chr(10)) == 1
    section = _norm_text(_section(PROFILE, "## What to write"))
    _require(section, ". end with the applicable", "terminal form from ## final response (hard contract).")
    assert "if the dispatching workflow explicitly supplies" not in section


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
