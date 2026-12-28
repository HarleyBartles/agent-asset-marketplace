from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]

pytestmark = pytest.mark.integration


def _collected_nodeids(marker_expression: str) -> set[str]:
    env = os.environ.copy()
    env.pop("REPO_STANDARDS_STAGED_SNAPSHOT", None)
    env.pop("REPO_STANDARDS_HOSTED_COMMIT", None)
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "--collect-only",
            "-q",
            "tests/repository",
            "-m",
            marker_expression,
        ],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode in {0, 5}, result.stdout + result.stderr
    return {line for line in result.stdout.splitlines() if line.startswith("tests/repository/")}


def test_hook_hosted_and_git_fixture_tests_are_collected_in_integration_lane() -> None:
    integration = _collected_nodeids("integration")
    fast = _collected_nodeids("not integration")

    expected_integration = {
        "tests/repository/test_tracked_hook_candidate.py::test_path_limited_commit_checks_the_temporary_candidate_and_preserves_separate_staged_work",
        "tests/repository/test_hosted_validation_workflow.py::test_hosted_workflow_executes_the_real_candidate_preserving_hook",
        "tests/repository/test_markdown_links.py::test_relative_rooted_and_external_links_and_agent_routed_doctrine_pass",
        "tests/repository/test_run_cli.py::test_ci_rejects_stale_marketplace_package_before_tests",
    }
    assert expected_integration <= integration
    assert "tests/repository/test_ruff_diff.py::test_main_returns_zero_when_no_python_files_changed" in fast
    assert any(nodeid.startswith("tests/repository/test_run_cli.py::") for nodeid in integration)
    assert any(nodeid.startswith("tests/repository/test_run_cli.py::") for nodeid in fast)
