import subprocess
import sys
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "install_profiles.py"


def write_fixture_source(tmp_path: Path) -> Path:
    source = tmp_path / "source"
    source.mkdir()
    (source / "implementer.md").write_text(
        "---\nname: implementer\n---\nportable implementer fixture\n",
        encoding="utf-8",
    )
    (source / "reviewer-marketplace.md").write_text(
        "---\nname: reviewer-marketplace\n---\nrepo-local decoy\n",
        encoding="utf-8",
    )
    return source


def run_installer(*args: object) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *[str(arg) for arg in args]],
        capture_output=True,
        text=True,
        check=False,
    )


def test_check_reports_missing_profiles_without_creating_target(tmp_path):
    source = write_fixture_source(tmp_path)
    target = tmp_path / "target"

    result = run_installer("--check", "--source", source, "--target", target)

    assert result.returncode == 1
    assert "would be added or updated" in result.stdout
    assert "restart" not in (result.stdout + result.stderr).lower()
    assert not target.exists()


def test_preview_is_the_default_and_does_not_create_target(tmp_path):
    source = write_fixture_source(tmp_path)
    target = tmp_path / "target"

    result = run_installer("--source", source, "--target", target)

    assert result.returncode == 1
    assert "would be added or updated" in result.stdout
    assert "restart" not in (result.stdout + result.stderr).lower()
    assert not target.exists()


def test_apply_installs_shipped_profiles_preserves_unrelated_and_warns_restart(tmp_path):
    source = write_fixture_source(tmp_path)
    target = tmp_path / "target"
    target.mkdir()
    unrelated = target / "local-custom.md"
    original_bytes = b"local custom profile bytes\n"
    unrelated.write_bytes(original_bytes)

    result = run_installer("--apply", "--source", source, "--target", target)

    assert result.returncode == 0
    assert "restart" in (result.stdout + result.stderr).lower()
    assert unrelated.read_bytes() == original_bytes
    assert (target / "implementer.md").read_bytes() == (source / "implementer.md").read_bytes()
    assert not (target / "reviewer-marketplace.md").exists()


def test_apply_updates_drifted_shipped_profile(tmp_path):
    source = write_fixture_source(tmp_path)
    target = tmp_path / "target"
    target.mkdir()
    drifted = target / "implementer.md"
    drifted.write_text("old installed copy\n", encoding="utf-8")

    result = run_installer("--apply", "--source", source, "--target", target)

    assert result.returncode == 0
    assert drifted.read_bytes() == (source / "implementer.md").read_bytes()
    assert "updated" in result.stdout


def test_second_check_is_clean_after_apply(tmp_path):
    source = write_fixture_source(tmp_path)
    target = tmp_path / "target"

    first = run_installer("--apply", "--source", source, "--target", target)
    second = run_installer("--check", "--source", source, "--target", target)

    assert first.returncode == 0
    assert second.returncode == 0
    assert "already installed" in second.stdout
    assert "restart" not in (second.stdout + second.stderr).lower()


def test_help_scopes_diff_output_to_preview_mode():
    result = run_installer("--help")

    assert result.returncode == 0
    help_text = " ".join(result.stdout.lower().split())
    assert "--diff" in help_text
    assert "would change in preview mode" in help_text


def test_apply_with_empty_source_does_not_create_target(tmp_path):
    source = tmp_path / "empty-source"
    source.mkdir()
    target = tmp_path / "target"

    result = run_installer("--apply", "--source", source, "--target", target)

    assert result.returncode == 0
    assert "No shipped .md profile assets found" in result.stdout
    assert not target.exists()


def test_check_and_preview_with_empty_source_are_inconclusive(tmp_path):
    source = tmp_path / "empty-source"
    source.mkdir()
    target = tmp_path / "target"

    for mode_args in (("--check",), ()):
        result = run_installer(*mode_args, "--source", source, "--target", target)

        assert result.returncode == 1
        assert "error:" in result.stderr.lower()
        assert "no shipped .md profile assets found" in result.stderr.lower()
        assert "cannot confirm" in result.stderr.lower()
        assert not target.exists()


def test_missing_source_is_an_error_without_creating_target(tmp_path):
    source = tmp_path / "missing-source"
    target = tmp_path / "target"

    result = run_installer("--source", source, "--target", target)

    assert result.returncode == 1
    assert "source directory does not exist" in result.stderr
    assert not target.exists()


def test_preview_diff_emits_unified_diff_markers(tmp_path):
    source = write_fixture_source(tmp_path)
    target = tmp_path / "target"

    result = run_installer("--diff", "--source", source, "--target", target)

    assert result.returncode == 1
    assert "---" in result.stdout
    assert "+++" in result.stdout
    assert "@@" in result.stdout
    assert not target.exists()


def test_apply_diff_combination_fails_before_mutation(tmp_path):
    source = write_fixture_source(tmp_path)
    target = tmp_path / "target"

    result = run_installer("--apply", "--diff", "--source", source, "--target", target)

    assert result.returncode == 1
    assert "--diff is only valid in preview mode" in result.stderr
    assert not target.exists()


def test_check_apply_conflict_fails_before_mutation(tmp_path):
    source = write_fixture_source(tmp_path)
    target = tmp_path / "target"

    result = run_installer("--check", "--apply", "--source", source, "--target", target)

    assert result.returncode == 1
    assert "mutually exclusive" in result.stderr
    assert not target.exists()
