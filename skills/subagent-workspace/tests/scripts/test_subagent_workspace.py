from __future__ import annotations

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[4]
SCRIPTS = ROOT / "skills/subagent-workspace/scripts"


def _git(cwd: Path, *args: str) -> str:
    result = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True)
    return result.stdout.strip()


def _repo(tmp_path: Path) -> Path:
    repo = tmp_path / "example repo"
    repo.mkdir(parents=True)
    _git(repo, "init")
    _git(repo, "config", "user.email", "test@example.invalid")
    _git(repo, "config", "user.name", "Test User")
    (repo / "seed.txt").write_text("seed\n", encoding="utf-8")
    _git(repo, "add", "seed.txt")
    _git(repo, "commit", "-m", "seed")
    return repo


def _run(script: str, cwd: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / script), *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=check,
    )


def test_workspace_disambiguates_same_basename_by_canonical_plan_identity(tmp_path: Path):
    repo = _repo(tmp_path)
    first = repo / "plans" / "one" / "upgrade.md"
    second = repo / "plans" / "two" / "upgrade.md"
    first.parent.mkdir(parents=True)
    second.parent.mkdir(parents=True)
    first.write_text("# First\n", encoding="utf-8")
    second.write_text("# Second\n", encoding="utf-8")

    first_workspace = Path(_run("workspace.py", repo, "--apply", str(first)).stdout.strip())
    second_workspace = Path(_run("workspace.py", repo, "--apply", str(second)).stdout.strip())

    assert first_workspace != second_workspace
    assert first_workspace.parent == second_workspace.parent
    assert (first_workspace / ".plan-identity").read_text(encoding="utf-8") == str(first.resolve())
    assert (second_workspace / ".plan-identity").read_text(encoding="utf-8") == str(second.resolve())


def test_workspace_adopts_markerless_legacy_candidate_once(tmp_path: Path):
    repo = _repo(tmp_path)
    plan_one = repo / "a" / "upgrade.md"
    plan_two = repo / "b" / "upgrade.md"
    plan_one.parent.mkdir()
    plan_two.parent.mkdir()
    plan_one.write_text("# One\n", encoding="utf-8")
    plan_two.write_text("# Two\n", encoding="utf-8")

    preview = Path(_run("workspace.py", repo, str(plan_one)).stdout.strip())
    preview.mkdir(parents=True)
    (preview / "legacy.txt").write_text("keep\n", encoding="utf-8")

    adopted = Path(_run("workspace.py", repo, "--apply", str(plan_one)).stdout.strip())
    disambiguated = Path(_run("workspace.py", repo, "--apply", str(plan_two)).stdout.strip())

    assert adopted == preview
    assert (adopted / "legacy.txt").is_file()
    assert disambiguated != adopted
    assert not (disambiguated / "legacy.txt").exists()


def test_workspace_sanitizes_repo_and_branch_and_defaults_to_check(tmp_path: Path):
    repo = _repo(tmp_path)
    _git(repo, "checkout", "-b", "feature/slash")
    plan = repo / "plan.md"
    plan.write_text("# Plan\n", encoding="utf-8")

    workspace = Path(_run("workspace.py", repo, str(plan)).stdout.strip())

    assert any(part.startswith("feature-slash-") for part in workspace.parts)
    assert workspace.parts[-4] == "_agent-scratch"
    assert not workspace.exists()


def test_workspace_identity_segments_resist_sanitization_collisions(tmp_path: Path):
    first_repo = _repo(tmp_path / "one")
    second_repo = _repo(tmp_path / "two")
    first_plan = first_repo / "plan.md"
    second_plan = second_repo / "plan.md"
    first_plan.write_text("# Plan\n", encoding="utf-8")
    second_plan.write_text("# Plan\n", encoding="utf-8")
    _git(first_repo, "checkout", "-b", "feature/slash")
    _git(second_repo, "checkout", "-b", "feature-slash")

    first = Path(_run("workspace.py", first_repo, "--apply", str(first_plan)).stdout.strip())
    second = Path(_run("workspace.py", second_repo, "--apply", str(second_plan)).stdout.strip())

    assert first != second
    assert (first.parent / ".workspace-identity").is_file()
    assert (second.parent / ".workspace-identity").is_file()


def test_workspace_reuses_matching_suffixed_identity_after_lower_slot_removed(tmp_path: Path):
    repo = _repo(tmp_path)
    first_plan = repo / "a" / "upgrade.md"
    second_plan = repo / "b" / "upgrade.md"
    first_plan.parent.mkdir()
    second_plan.parent.mkdir()
    first_plan.write_text("# First\n", encoding="utf-8")
    second_plan.write_text("# Second\n", encoding="utf-8")
    first = Path(_run("workspace.py", repo, "--apply", str(first_plan)).stdout.strip())
    second = Path(_run("workspace.py", repo, "--apply", str(second_plan)).stdout.strip())

    for child in first.iterdir():
        child.unlink()
    first.rmdir()

    assert Path(_run("workspace.py", repo, "--apply", str(second_plan)).stdout.strip()) == second


def test_task_brief_prepends_the_binding_plan_header_without_bom(tmp_path: Path):
    repo = _repo(tmp_path)
    plan = repo / "plan.md"
    plan.write_text(
        "# Plan\n\n## Global Constraints\n\nUse Python 3.12.\n\n### Task 1: One\nbody\n\n### Task 2: Two\nother\n",
        encoding="utf-8",
    )

    result = _run("task_brief.py", repo, "--apply", str(plan), "1")
    output = Path(result.stdout.strip().split("wrote ", 1)[1].split(": ", 1)[0])
    content = output.read_text(encoding="utf-8")

    assert content.startswith("> **From the plan header.**")
    assert "Use Python 3.12." in content
    assert "### Task 1" in content
    assert not output.read_bytes().startswith(b"\xef\xbb\xbf")
    assert "Task 2" not in content


def test_task_brief_excludes_final_plan_footer_and_reports_the_boundary(tmp_path: Path):
    repo = _repo(tmp_path)
    plan = repo / "plan.md"
    plan.write_text(
        "# Plan\n\n### Task 1: Only\nbody\n\n## Final verification\n\nRun: `pytest`\nExpected: PASS\n",
        encoding="utf-8",
    )

    result = _run("task_brief.py", repo, "--apply", str(plan), "1")
    output = Path(result.stdout.strip().split("wrote ", 1)[1].split(": ", 1)[0])

    assert "Final verification" not in output.read_text(encoding="utf-8")
    assert "ends before the plan-level heading" in result.stderr


def test_task_brief_matches_alphanumeric_and_nested_task_ids_without_prefix_confusion(tmp_path: Path):
    repo = _repo(tmp_path)
    plan = repo / "plan.md"
    plan.write_text(
        "# Plan\n\n"
        "## Task Overview\n\nShared context.\n\n"
        "### Task A1: First\n\nBODY-A1\n\n"
        "#### Task notes\n\nStill part of A1.\n\n"
        "### Task A10: Later\n\nBODY-A10\n\n"
        "### Task 6: Numbered\n\nBODY-6\n\n"
        "### Task 6b: Sub-task\n\nBODY-6B\n\n"
        "### Task 2.1: Dotted\n\nBODY-2.1\n",
        encoding="utf-8",
    )
    out = repo / "brief.md"

    for task, marker in (
        ("A1", "BODY-A1"),
        ("A10", "BODY-A10"),
        ("6", "BODY-6"),
        ("6b", "BODY-6B"),
        ("2.1", "BODY-2.1"),
    ):
        result = _run("task_brief.py", repo, "--apply", str(plan), task, str(out))
        assert result.returncode == 0
        content = out.read_text(encoding="utf-8")
        assert marker in content
        other_markers = {"BODY-A1", "BODY-A10", "BODY-6", "BODY-6B", "BODY-2.1"} - {marker}
        assert not any(other in content.splitlines() for other in other_markers)
        if task == "A1":
            assert "Still part of A1." in content

    missing = _run("task_brief.py", repo, "--apply", str(plan), "2", str(out), check=False)
    assert missing.returncode == 3


def test_task_brief_keeps_matching_subtasks_and_bounds_deeper_independent_tasks(tmp_path: Path):
    repo = _repo(tmp_path)
    plan = repo / "plan.md"
    plan.write_text(
        "### Task 7: Parent\n\nBODY-7\n\n"
        "#### Task 7a: First part\n\nBODY-7A\n\n"
        "#### Task 7b: Second part\n\nBODY-7B\n\n"
        "### Task 8: Next\n\nBODY-8\n\n"
        "## Task 9: Shallower heading\n\nBODY-9\n\n"
        "### Task 10: Deeper, but not a sub-task\n\nBODY-10\n",
        encoding="utf-8",
    )
    out = repo / "brief.md"

    result = _run("task_brief.py", repo, "--apply", str(plan), "7", str(out))
    content = out.read_text(encoding="utf-8")
    assert result.returncode == 0
    assert all(marker in content for marker in ("BODY-7", "BODY-7A", "BODY-7B"))
    assert "BODY-8" not in content

    result = _run("task_brief.py", repo, "--apply", str(plan), "9", str(out))
    content = out.read_text(encoding="utf-8")
    assert result.returncode == 0
    assert "BODY-9" in content
    assert "BODY-10" not in content


def test_task_brief_reports_translated_task_shaped_headings(tmp_path: Path):
    repo = _repo(tmp_path)
    plan = repo / "plan.md"
    plan.write_text("# Plan\n\n## Tarea 1: Banner\n\nBody\n\n## Tarea 2: Segunda\n", encoding="utf-8")

    result = _run("task_brief.py", repo, "--apply", str(plan), "1", check=False)

    assert result.returncode == 3
    assert 'English word "Task"' in result.stderr
    assert "## Tarea 1: Banner" in result.stderr
    assert "## Tarea 2: Segunda" in result.stderr


def test_task_brief_unclosed_fence_exit_matches_whether_active_task_is_unbounded(tmp_path: Path):
    repo = _repo(tmp_path)
    plan = repo / "plan.md"
    plan.write_text(
        "# Plan\n\n"
        "### Task 1: First task\n\n"
        "```typescript\nconst x = 1\n```\n\n"
        "```typescript\nconst y = 2\n\n"
        "### Task 2: Second task\n\nTASK-2-MARKER\n",
        encoding="utf-8",
    )
    out = repo / "brief.md"

    active = _run("task_brief.py", repo, "--apply", str(plan), "1", str(out), check=False)
    assert active.returncode == 4
    assert "line 9" in active.stderr
    assert "never closes" in active.stderr
    assert not out.exists()

    hidden = _run("task_brief.py", repo, "--apply", str(plan), "2", str(out), check=False)
    assert hidden.returncode == 3
    assert "never closes" in hidden.stderr
    assert "no heading matching 'Task 2'" in hidden.stderr


def test_workspace_and_cached_brief_survive_plan_deletion(tmp_path: Path):
    repo = _repo(tmp_path)
    plan = repo / "plan.md"
    plan.write_text("# Plan\n\n### Task 1: One\nbody\n", encoding="utf-8")
    first = _run("task_brief.py", repo, "--apply", str(plan), "1")
    first_output = Path(first.stdout.strip().split("wrote ", 1)[1].split(": ", 1)[0])
    workspace = Path(_run("workspace.py", repo, "--apply", str(plan)).stdout.strip())
    plan.unlink()

    assert Path(_run("workspace.py", repo, str(plan)).stdout.strip()) == workspace
    second = _run("task_brief.py", repo, "--apply", str(plan), "1")
    assert "serving cached brief" in second.stderr
    second_output = Path(second.stdout.strip().split("wrote ", 1)[1].split(": ", 1)[0])
    assert second_output == first_output
    assert "### Task 1" in second_output.read_text(encoding="utf-8")

    explicit_output = repo / "cached-copy.md"
    preview = _run("task_brief.py", repo, str(plan), "1", str(explicit_output))
    assert preview.returncode == 0
    assert "would write" in preview.stdout
    assert not explicit_output.exists()


def test_review_package_missing_plan_validation_does_not_create_workspace(tmp_path: Path):
    repo = _repo(tmp_path)
    base = _git(repo, "rev-parse", "HEAD")
    (repo / "seed.txt").write_text("seed\nchanged\n", encoding="utf-8")
    _git(repo, "add", "seed.txt")
    _git(repo, "commit", "-m", "change")
    head = _git(repo, "rev-parse", "HEAD")
    missing_plan = repo / "missing.md"
    workspace_root = Path(_run("workspace.py", repo).stdout.strip())
    assert not workspace_root.exists()

    result = _run("review_package.py", repo, "--apply", str(missing_plan), base, head, check=False)

    assert result.returncode == 2
    assert "no such plan file" in result.stderr
    assert not workspace_root.exists()


def test_review_package_rejects_empty_and_non_descendant_ranges(tmp_path: Path):
    repo = _repo(tmp_path)
    base = _git(repo, "rev-parse", "HEAD")

    empty = _run("review_package.py", repo, "--apply", "-", base, base, check=False)
    assert empty.returncode == 3
    assert "empty review range" in empty.stderr

    _git(repo, "checkout", "--orphan", "unrelated")
    _git(repo, "rm", "-rf", ".")
    (repo / "other.txt").write_text("other\n", encoding="utf-8")
    _git(repo, "add", "other.txt")
    _git(repo, "commit", "-m", "other")
    head = _git(repo, "rev-parse", "HEAD")

    unrelated = _run("review_package.py", repo, "--apply", "-", base, head, check=False)
    assert unrelated.returncode == 3
    assert "not a descendant" in unrelated.stderr


def test_review_package_contains_commits_stat_and_context_diff(tmp_path: Path):
    repo = _repo(tmp_path)
    base = _git(repo, "rev-parse", "HEAD")
    (repo / "seed.txt").write_text("seed\nchanged\n", encoding="utf-8")
    _git(repo, "add", "seed.txt")
    _git(repo, "commit", "-m", "change")
    head = _git(repo, "rev-parse", "HEAD")

    result = _run("review_package.py", repo, "--apply", "-", base, head)
    output = Path(result.stdout.strip().split("wrote ", 1)[1].split(": ", 1)[0])
    content = output.read_text(encoding="utf-8")

    assert not output.read_bytes().startswith(b"\xef\xbb\xbf")
    assert "## Commits" in content and "change" in content
    assert "## Files changed" in content and "seed.txt" in content
    assert "## Diff" in content and "@@" in content


def test_review_package_decodes_utf8_diff_on_windows(tmp_path: Path):
    repo = _repo(tmp_path)
    base = _git(repo, "rev-parse", "HEAD")
    (repo / "unicode.txt").write_text("Native → review\n", encoding="utf-8")
    _git(repo, "add", "unicode.txt")
    _git(repo, "commit", "-m", "add unicode")
    head = _git(repo, "rev-parse", "HEAD")

    result = _run("review_package.py", repo, "--apply", "-", base, head)
    output = Path(result.stdout.strip().split("wrote ", 1)[1].split(": ", 1)[0])

    assert "Native → review" in output.read_text(encoding="utf-8")


def test_review_package_uses_the_callers_worktree_when_plan_lives_in_main_checkout(tmp_path: Path):
    repo = _repo(tmp_path)
    plan = repo / "plan.md"
    plan.write_text("# Plan\n\n### Task 1: One\nbody\n", encoding="utf-8")
    _git(repo, "add", "plan.md")
    _git(repo, "commit", "-m", "add plan")
    base = _git(repo, "rev-parse", "HEAD")
    worktree = tmp_path / "linked worktree"
    _git(repo, "worktree", "add", "-b", "task-branch", str(worktree), base)

    (worktree / "seed.txt").write_text("seed\nworktree change\n", encoding="utf-8")
    _git(worktree, "add", "seed.txt")
    _git(worktree, "commit", "-m", "worktree change")
    head = _git(worktree, "rev-parse", "HEAD")

    result = _run("review_package.py", worktree, "--apply", str(plan), base, head)

    assert result.returncode == 0
    output = Path(result.stdout.strip().split("wrote ", 1)[1].split(": ", 1)[0])
    assert "worktree change" in output.read_text(encoding="utf-8")


def test_explicit_output_paths_require_an_existing_directory(tmp_path: Path):
    repo = _repo(tmp_path)
    plan = repo / "plan.md"
    plan.write_text("### Task 1: One\nbody\n", encoding="utf-8")
    base = _git(repo, "rev-parse", "HEAD")
    (repo / "seed.txt").write_text("seed\nchanged\n", encoding="utf-8")
    _git(repo, "add", "seed.txt")
    _git(repo, "commit", "-m", "change")
    head = _git(repo, "rev-parse", "HEAD")
    missing_output = repo / "missing" / "out.md"

    brief = _run("task_brief.py", repo, "--apply", str(plan), "1", str(missing_output), check=False)
    assert brief.returncode == 2
    assert "output directory does not exist" in brief.stderr

    review = _run("review_package.py", repo, "--apply", "-", base, head, str(missing_output), check=False)
    assert review.returncode == 2
    assert "output directory does not exist" in review.stderr


def test_python_helpers_expose_help_and_default_to_read_only(tmp_path: Path):
    repo = _repo(tmp_path)
    plan = repo / "plan.md"
    plan.write_text("### Task 1: One\nbody\n", encoding="utf-8")
    base = _git(repo, "rev-parse", "HEAD")

    for script in ("workspace.py", "task_brief.py", "review_package.py"):
        help_result = _run(script, repo, "--help")
        assert help_result.returncode == 0
        assert "mixed:" in help_result.stdout
        assert _run(script, repo, "--check").returncode == 0

    brief = _run("task_brief.py", repo, str(plan), "1")
    assert "would write" in brief.stdout
    review = _run("review_package.py", repo, "-", base, base, check=False)
    assert review.returncode == 3
    assert not list(tmp_path.rglob("review-*.diff"))
