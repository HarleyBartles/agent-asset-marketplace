# Commit Hook Fast Lane Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use subagent-driven-development or executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make the tracked commit hook a fast candidate-preserving feedback lane while hosted CI remains the complete exact-head merge gate.

**Architecture:** Split the command bus into measured validation and test lanes, clamp repository tooling to Python 3.12, mark integration tests explicitly, and let the candidate-owned hook contract select `commit-gate` locally or `ci` in hosted mode. Update the portable tracked-hook standard into a cost-model-aware validation-lane standard: local hook depth is explicit repository policy layered on the hosted free/paid CI lane, not inferred from repository visibility.

**Tech Stack:** Python 3.12 command bus, Bash tracked hook, pytest markers, GitHub Actions, Markdown operating standards, repository marketplace generation.

**Execution Strategy:** `executing-plans` - chosen by the user because the runtime, lane, marker, and hook-contract tasks are tightly coupled and must land as one self-describing migration before independent whole-branch review.

**Status:** completed-awaiting-retirement

**Spec:** `.agents/specs/2026-12-26-commit-hook-fast-lane-design.md`

## Global Constraints

- Use Python 3.12 as the only supported repository runtime in this slice; do not introduce a venv.
- Do not add `pytest-xdist` or a general parallel task scheduler in this slice.
- The hook validates the exact candidate, does not mutate or stage maintained files, and remains mandatory for agents.
- Ordinary merge requires a full hosted validation run green on the exact current PR head; a metadata-only skipped workflow is never merge evidence.
- Hosted free/paid lane names describe when hosted runner capacity is spent. Local hook depth is a separate explicitly certified policy, never inferred silently from repository visibility.
- This repository selects the fast-commit local profile because its hosted policy is the public/free-minute lane with early hosted validation. Private paid-minute repositories may select a fuller local profile under the revised portable standard.
- Marketplace freshness remains in the commit hook. The hook rejects stale generated output with the exact regeneration repair command; it never regenerates or stages output.
- Preserve focused repair and recheck commands, including path scoping for lint, format, and normalize.
- Do not implement affected-file test selection in this slice.
- Do not update portable skill examples that intentionally use `py -3` outside this repository's owned gate merely because the repository runtime is pinned.
- Update generated `dist/` output only through `py -3.12 tools/run.py marketplace --apply` after canonical source edits.
- Retire `.agents/plans/2026-12-26-resource-closeout-review-fixes.md` in the first substantive implementation commit, because it is `completed-awaiting-retirement` in this successor slice's base.

## Measured planning evidence

- Real hooked specification commit `f0bb2049e`: 114.558s wall clock.
- Hook candidate clone/materialization/mutation-check/cleanup overhead with a no-op candidate gate: 4.062s, 4.454s, and 4.760s across three runs.
- Python 3.12 `tests/repository`: 83.74s for 140 tests. The single full-clone stale-marketplace test cost 38.54s; hook and hosted workflow integration files cost about 20.85s combined in the slowest-duration aggregate.
- Python 3.12 `tests/shipping`: 22.27s test time, dominated by the isolated tracked-hook package test at 19.15s.
- Python 3.12 projected fast subset: 131 passed, 1 skipped, 8 deselected in 6.77s when hook/hosted/markdown-link integration files and eight heavier command-bus integration tests were excluded.
- Direct validator timings under Python 3.12: `validate_tool_cli` 10.108s, `validate_skill_scripts` 4.074s, `build_marketplace --check` 4.251s, markdown-link validation 0.483s, authority assets 0.366s, agent routers 0.158s, standards structure 0.150s.
- Do not commit these measurements as receipts. They justify the lane split; durable evidence is instrumentation and reproducible commands.

## Review Focus

- A Python 3.13/3.15 or wrong-package invocation fails before expensive validation and prints a Python 3.12 setup repair path.
- A local commit candidate never starts integration-marked or shipping tests, while hosted mode still runs the complete `ci` lane.
- Marketplace staleness is still rejected locally before tests with the exact `marketplace --apply` repair and focused recheck.
- Test lane membership is executable pytest behavior, not a naming convention alone; moving or mis-marking hook integration tests is detected.
- The portable standard does not claim every repository should use a fast hook; it requires an explicit local-depth policy compatible with the hosted free/paid runner-spend lane.

## Plan ingress

The base worktree is `Z:\_agent-worktrees\agent-asset-marketplace\commit-hook-performance` on branch `commit-hook-performance`. The specification commit is `f0bb2049e`. `.agents/plans/2026-12-26-resource-closeout-review-fixes.md` is complete and awaiting retirement; remove it in the first substantive implementation commit after verifying no part of its scope remains active. Keep the specification tracked through this completing PR.

The related hosted-CI-lane slice owns trigger and runner-spend policy. Do not edit trigger types, draft behavior, concurrency groups, or merge-evidence mechanics here except where workflow text must continue to invoke the tracked hook in hosted mode.

---

### Task 1: Python 3.12 runtime clamp and dependency bootstrap

**Files:**
- Modify: `tools/run.py`
- Modify: `tools/run`
- Modify: `tools/run.ps1`
- Modify: `tests/repository/test_run_cli.py`
- Create: `tests/repository/test_python_runtime.py`

**Interfaces:**
- Consumes: existing `main(argv)`, `_run_steps`, `_TASKS`, and wrapper entrypoints in `tools/run` and `tools/run.ps1`.
- Produces: `SUPPORTED_PYTHON_VERSION = (3, 12)`, `_running_python_version() -> tuple[int, int]`, `_distribution_version(name: str) -> str | None`, `_check_python_runtime(ctx: Ctx) -> None`, `_python312_command() -> list[str]`, a check-only `python-runtime` target, and an apply-only `install-deps` target.

- [x] **Step 1: Write the failing runtime tests**

In `tests/repository/test_python_runtime.py`, add tests named:

```python
def test_non_312_python_fails_before_expensive_target_work(monkeypatch, capsys)
def test_python_runtime_checks_exact_and_minimum_requirements(monkeypatch)
def test_install_deps_is_the_only_bootstrap_exception(monkeypatch)
```

The first test monkeypatches `run._running_python_version` to `(3, 15)`, monkeypatches `run._run_steps` to fail if reached, invokes `run.main(["inventory", "--check"])`, and asserts exit code 2 plus a message naming Python 3.12. The second monkeypatches `run._distribution_version` so `pytest` is `9.2.0` while requirements say `9.0.3`, and asserts the runtime target rejects the mismatch before target work. The third monkeypatches `_running_python_version` to a wrong version, `_python312_command` to a harmless fake command vector, and `_run` to record rather than execute pip; it asserts `install-deps --apply` is allowed to start under the wrong outer interpreter because it is the bootstrap path, while unrelated targets are not.

Add a small test in `test_run_cli.py` asserting repair commands render `py -3.12` on Windows rather than `py -3`; use monkeypatched `os.name` or extract the platform-specific command choice so the test is not host-dependent.

- [x] **Step 2: Run the tests and verify they fail**

Run: `py -3.12 -m pytest tests/repository/test_python_runtime.py tests/repository/test_run_cli.py -q`
Expected: the new runtime tests fail because no clamp or `install-deps` target exists.

- [x] **Step 3: Implement runtime validation and bootstrap install**

In `tools/run.py`:

- define `SUPPORTED_PYTHON_VERSION = (3, 12)`;
- implement `_running_python_version() -> tuple[int, int]` as the monkeypatchable current major/minor accessor;
- implement `_distribution_version(name: str) -> str | None` as the monkeypatchable `importlib.metadata` lookup boundary;
- implement `_check_python_runtime` so it rejects any major/minor other than 3.12 and validates the distributions declared in `requirements.txt`, including exact `==` pins and simple `>=` floors;
- add `python-runtime` as a check-only target whose repair text tells the user to install or select Python 3.12 and run the pinned dependency installer;
- add `install-deps` as an apply-only target that resolves a real Python 3.12 interpreter and runs `<resolved-python> -m pip install -r requirements.txt`;
- implement `_python312_command() -> list[str]`, preferring `py -3.12` on Windows and probing `python3.12`, then `python3`, then `python` elsewhere for an actual 3.12 interpreter;
- make `main` enforce the inexpensive interpreter-only clamp for all targets except target discovery/help, `python-runtime`, and `install-deps`; keep distribution validation in the `python-runtime` target so gate timing attributes prerequisite cost explicitly;
- update `_command_for` and user-facing command-bus help to use `py -3.12` on Windows and a validated Python 3.12 command elsewhere.

Keep the requirements parser limited to the simple uncommented requirement forms already present in `requirements.txt`; do not add a packaging dependency.

Update `_bus_fixture` and any other test fixture that copies `tools/run.py` into a disposable repository so it also copies `requirements.txt`. The runtime guard must not silently become optional merely because a fixture omitted the dependency manifest.

- [x] **Step 4: Clamp the shell and PowerShell wrappers**

Update `tools/run` and `tools/run.ps1` so they select Python 3.12 explicitly and fail with a clear prerequisite message when no validated 3.12 interpreter exists. Do not fall back silently from a wrong `python3` to another wrong `python`. Preserve direct script execution and argument forwarding.

- [x] **Step 5: Run focused tests and mutation-prove the guard**

Run: `py -3.12 -m pytest tests/repository/test_python_runtime.py tests/repository/test_run_cli.py -q`
Expected: PASS. Temporarily weaken the version comparison to accept 3.15, confirm `test_non_312_python_fails_before_expensive_target_work` fails, restore the implementation, and rerun the focused test.

### Task 2: Fast validation lanes and ordered timing instrumentation

**Files:**
- Modify: `tools/run.py`
- Modify: `tests/repository/test_run_cli.py`
- Create: `tests/repository/test_validation_lanes.py`

**Interfaces:**
- Consumes: `python-runtime` from Task 1.
- Produces: `validate-fast`, `validate-tool-cli`, `repo-standards-fast`, `validate-skill-scripts`, `tests-fast`, `tests-integration`, `commit-gate`, `_run_validate_fast(ctx)`, `_run_validate_tool_cli(ctx)`, `_run_repo_standards_fast(ctx)`, `_run_validate_skill_scripts(ctx)`, `_run_fast_tests(ctx)`, `_run_integration_tests(ctx)`, `_resolve_commit_gate_deps() -> list[str]`, `_run_commit_gate(ctx)`, and duration output from `_run_steps`.

- [x] **Step 6: Write the failing lane-composition tests**

In `tests/repository/test_validation_lanes.py`, add tests named:

```python
def test_commit_gate_resolves_measured_fast_targets_in_order()
def test_ci_expands_fast_lane_then_remaining_complete_gate_targets()
def test_fast_validation_targets_split_expensive_tool_and_script_validation(monkeypatch)
def test_fast_and_integration_targets_invoke_pytest_lane_selection(monkeypatch)
def test_run_steps_report_ordered_target_durations(capsys)
```

Pin this exact `commit-gate` expansion from `_resolve_commit_gate_deps()`:

```python
[
    "python-runtime",
    "normalize",
    "lint",
    "format",
    "validate-fast",
    "repo-standards-fast",
    "inventory",
    "marketplace",
    "tests-fast",
]
```

Pin this exact complete `ci` expansion:

```python
[
    "python-runtime",
    "normalize",
    "lint",
    "format",
    "validate-fast",
    "repo-standards-fast",
    "inventory",
    "marketplace",
    "tests-fast",
    "validate-skill-scripts",
    "validate-tool-cli",
    "tests-integration",
    "tests-shipping",
]
```

For the split test, monkeypatch `run._run` and assert `validate-fast` invokes authority assets, agent-router validation, markdown-link validation, and diff whitespace validation but not `validate_tool_cli.py`; assert `repo-standards-fast` invokes `check_agent_standards.py` but not `validate_skill_scripts.py`.

For the pytest lane test, monkeypatch `run._run` and assert `tests-fast` invokes:

```python
[sys.executable, "-m", "pytest", "-q", "tests/build", "tests/repository", "-m", "not integration"]
```

and `tests-integration` invokes:

```python
[sys.executable, "-m", "pytest", "-q", "tests/build", "tests/repository", "-m", "integration"]
```

Update existing `test_run_cli.py` expectations that pin the old CI order, fail-fast `validate` target, or exactly three test suites. The new behavior under test is fail-fast expansion through the lane targets, not preservation of the old target names.

- [x] **Step 7: Run the tests and verify they fail**

Run: `py -3.12 -m pytest tests/repository/test_validation_lanes.py -q`
Expected: FAIL because the lane targets do not exist.

- [x] **Step 8: Implement validation lane targets**

Refactor without changing the behavior of the existing manual `validate` and `repo-standards` targets:

- `_run_validate_fast` contains authority assets, `validate_agents_md.py`, markdown-link validation, and `_git_diff_check`.
- `_run_validate_tool_cli` contains `tools/validate_tool_cli.py`.
- `_run_validate` calls the fast and tool-cli validation so the existing manual target remains the complete validation convenience target.
- `_run_repo_standards_fast` contains `tools/check_agent_standards.py --check`.
- `_run_validate_skill_scripts` contains `tools/validate_skill_scripts.py --root skills --check`.
- `_run_repo_standards` calls both standards validators so the existing manual target remains complete.

Register `validate-fast`, `validate-tool-cli`, `repo-standards-fast`, `validate-skill-scripts`, `tests-fast`, `tests-integration`, and `commit-gate`.

Implement `_run_fast_tests` and `_run_integration_tests` with the exact pytest commands pinned in Step 6. Both must strip `REPO_STANDARDS_STAGED_SNAPSHOT` and `REPO_STANDARDS_HOSTED_COMMIT` in the same way as the existing `_run_python_tests` helper.

Make `commit-gate` a check-only meta-target with these declared dependencies in order:

```python
(
    "python-runtime",
    "normalize",
    "lint",
    "format",
    "validate-fast",
    "repo-standards-fast",
    "inventory",
    "marketplace",
    "tests-fast",
)
```

Implement `_resolve_commit_gate_deps()` by resolving those dependencies and `_run_commit_gate(ctx)` by running each dependency in check mode fail-fast. Treat `commit-gate` like `ci` in `resolve_targets`: resolving the meta-target returns the meta-target itself, while its runner owns dependency expansion. Do not give it apply behavior or diagnostics aggregation.

Update `ci` dependencies to the complete explicit sequence pinned in Step 6 rather than nesting `commit-gate` as a dependency. This deliberate duplication of the target list keeps meta-target expansion simple and avoids hidden recursion. Preserve `ci` fail-fast and diagnostics behavior. Keep `tests-build` and `tests-repository` as manually callable focused compatibility targets, but do not use both them and the new lanes in `ci` because that would duplicate tests.

- [x] **Step 9: Implement duration instrumentation**

In `_run_steps`, measure each target with `time.monotonic()` and emit UTC timestamped start/end lines with `flush=True`, using a stable shape such as:

```text
[tools/run] === <target> (<mode>) start <utc-iso8601>
[tools/run] --- <target> (<mode>) end <utc-iso8601> elapsed 0.123s
[tools/run] --- <target> (<mode>) end <utc-iso8601> failed after 0.123s
```

The flush and explicit timestamps are required because child subprocess output otherwise interleaves misleadingly with buffered parent output. These lines are instrumentation, not committed benchmark receipts.

- [x] **Step 10: Run focused tests and mutation-prove lane membership**

Run: `py -3.12 -m pytest tests/repository/test_validation_lanes.py tests/repository/test_run_cli.py -q`
Expected: PASS. Temporarily add `tests-integration` to `commit-gate`, confirm the expansion test fails, restore it, and rerun.

### Task 3: Explicit fast and integration test tiers

**Files:**
- Modify: `pyproject.toml`
- Modify: `tools/run.py`
- Modify: `tests/repository/test_run_cli.py`
- Modify: `tests/repository/test_tracked_hook_candidate.py`
- Modify: `tests/repository/test_hosted_validation_workflow.py`
- Modify: `tests/repository/test_markdown_links.py`
- Create: `tests/repository/test_test_lanes.py`

**Interfaces:**
- Consumes: `tests-fast` and `tests-integration` target implementations from Task 2.
- Produces: pytest marker `integration` and executable lane-membership coverage.

- [x] **Step 11: Write the failing test-lane membership test**

In `tests/repository/test_test_lanes.py`, add a test named:

```python
def test_hook_hosted_and_git_fixture_tests_are_collected_in_integration_lane()
```

It uses pytest collection against `tests/repository` and asserts the integration lane includes at least these representative nodeids:

```text
tests/repository/test_tracked_hook_candidate.py::test_path_limited_commit_checks_the_temporary_candidate_and_preserves_separate_staged_work
tests/repository/test_hosted_validation_workflow.py::test_hosted_workflow_executes_the_real_candidate_preserving_hook
tests/repository/test_markdown_links.py::test_relative_rooted_and_external_links_and_agent_routed_doctrine_pass
tests/repository/test_run_cli.py::test_ci_rejects_stale_marketplace_package_before_tests
```

It also asserts the fast lane still collects `tests/repository/test_ruff_diff.py::test_main_returns_zero_when_no_python_files_changed` and that neither lane partitions by filename convention alone. Mark this collection test itself `integration` because it nests pytest.

- [x] **Step 12: Run the test and verify it fails**

Run: `py -3.12 -m pytest tests/repository/test_test_lanes.py -q`
Expected: FAIL because the integration marker and initial classifications do not exist.

- [x] **Step 13: Register the marker and mark integration behavior**

Add to `pyproject.toml`:

```toml
markers = [
    "integration: Git, hook, nested-pytest, multi-step filesystem, or slower end-to-end repository behavior",
]
```

Apply file-level `pytestmark = pytest.mark.integration` to:

- `tests/repository/test_tracked_hook_candidate.py`
- `tests/repository/test_hosted_validation_workflow.py`
- `tests/repository/test_markdown_links.py`

Apply individual `pytest.mark.integration` marks in `tests/repository/test_run_cli.py` to exactly these initial tests:

- `test_ci_rejects_stale_marketplace_package_before_tests`
- `test_bash_wrapper_delegates_to_runpy`
- `test_powershell_wrapper_delegates_to_runpy`
- `test_inventory_repair_hint_runs_the_bus_entrypoint_and_rechecks_only_inventory`
- `test_format_repair_and_recheck_commands_touch_only_selected_spaced_path`
- `test_normalize_repair_and_recheck_preserve_newline_count_and_scope`
- `test_staged_lint_candidate_ignores_an_unstaged_repair`
- `test_default_format_repair_is_scoped_to_failed_candidate_files`

Do not mark cheap one-shot CLI probes or monkeypatched unit tests merely because they import `subprocess`; lane membership is behavioral and measured. Future tests that use nested hooks, realistic Git worktrees, broad clones, or nested pytest must be marked at authoring time.

- [x] **Step 14: Confirm lane target integration**

Confirm the Task 2 `tests-fast` and `tests-integration` commands now select the intended marker partitions. If either target does not strip `REPO_STANDARDS_STAGED_SNAPSHOT` and `REPO_STANDARDS_HOSTED_COMMIT` exactly as the existing `_run_python_tests` helper does, correct that here. Keep `tests-build`, `tests-repository`, and `tests-shipping` manually callable compatibility targets.

- [x] **Step 15: Run and measure the lanes**

Run: `py -3.12 -m pytest tests/repository/test_test_lanes.py -q`
Expected: PASS.

Run: `py -3.12 tools/run.py tests-fast --check`
Expected: PASS, with the measured projected lane close to the 6.77s evidence rather than the 83.74s full repository suite.

Run: `py -3.12 tools/run.py tests-integration --check`
Expected: PASS. This lane may take tens of seconds; it is not part of the local commit lane.

Mutation proof: remove the file-level integration mark from `test_tracked_hook_candidate.py`, rerun the collection test, confirm it fails, restore the mark, and rerun.

### Task 4: Candidate-owned local/hosted hook lane selection

**Files:**
- Modify: `.agents/contracts/repo-standards-commands.json`
- Modify: `tools/hook_gate_adapter.sh`
- Modify: `githooks/pre-commit`
- Modify: `tools/check_agent_standards.py`
- Modify: `tests/repository/test_agent_standards.py`
- Modify: `tests/repository/test_tracked_hook_candidate.py`
- Modify: `tests/repository/test_hosted_validation_workflow.py`

**Interfaces:**
- Consumes: `commit-gate` and `ci` targets from Tasks 2 and 3 plus Python 3.12 resolution behavior from Task 1.
- Produces: contract keys `local-check` and `hosted-check`, adapter selection by `REPO_STANDARDS_GATE_MODE`, a validated Python 3.12 hook interpreter, and opt-in hook-stage timing through `REPO_HOOK_TIMING=1`.

- [x] **Step 16: Write failing contract and hook-lane tests**

Update or add tests so the accepted contract is exactly:

```json
{
  "local-check": [["@python", "tools/run.py", "commit-gate", "--check"]],
  "hosted-check": [["@python", "tools/run.py", "ci", "--check"]]
}
```

Add negative structural cases for a missing key, an unknown key, a `python` rather than `@python` executable placeholder, `--apply`, and `--diagnostics`.

In `test_tracked_hook_candidate.py`, change the fixture command bus so it records whether it was invoked as `commit-gate --check` or `ci --check` and fails otherwise. Add or update a test named:

```python
def test_local_hook_selects_commit_gate_and_hosted_hook_selects_ci()
```

It must run the same candidate through local and hosted modes and prove the local invocation used `commit-gate` while the hosted invocation used `ci`. Keep existing candidate-preservation, mutation-detection, repair-hint, and fail-closed adapter/contract tests intact.

Add a hook instrumentation test named:

```python
def test_hook_timing_output_distinguishes_candidate_setup_and_gate_execution()
```

With `REPO_HOOK_TIMING=1`, assert the hook emits ordered stage lines for at least `candidate-tree`, `candidate-materialized`, `gate-started`, `gate-finished`, and `mutation-check-finished`. Also assert timing lines are absent when the variable is unset, so ordinary commit output stays concise.

- [x] **Step 17: Run the tests and verify they fail**

Run: `py -3.12 -m pytest tests/repository/test_agent_standards.py tests/repository/test_tracked_hook_candidate.py tests/repository/test_hosted_validation_workflow.py -q`
Expected: FAIL because the contract schema and adapter still use only `ci --check`.

- [x] **Step 18: Implement explicit lane contract selection**

Change `.agents/contracts/repo-standards-commands.json` to the exact two-key schema above.

In `githooks/pre-commit`, export `REPO_STANDARDS_GATE_MODE=$MODE` before sourcing the candidate adapter.

Also in `githooks/pre-commit`, add a small timing helper controlled by `REPO_HOOK_TIMING=1`. Emit flush-ordered lines containing a UTC or epoch timestamp for `candidate-tree`, `candidate-materialized`, `gate-started`, `gate-finished`, `mutation-check-finished`, and cleanup entry. Do not print them by default; the opt-in variable is the durable reproducible measurement interface for hook orchestration overhead.

In `tools/hook_gate_adapter.sh`:

- resolve a validated Python 3.12 interpreter before executing the embedded Python gate, preferring `py -3.12` on Windows and probing explicit candidates elsewhere;
- fail before gate execution with a clear prerequisite message when no Python 3.12 interpreter exists;
- require the declaration object to contain exactly `local-check` and `hosted-check` with the exact vectors above;
- select `local-check` when `REPO_STANDARDS_GATE_MODE=local` and `hosted-check` when it is `hosted`; fail closed for a missing or unexpected mode;
- continue using `sys.executable` for `@python` so all child validation stays in the validated interpreter.

Update `tools/check_agent_standards.py` to enforce the same schema and exact target vectors. Keep unknown-field, mutation, and malformed-command rejection.

- [x] **Step 19: Run focused hook tests and mutation-prove lane selection**

Run: `py -3.12 -m pytest tests/repository/test_agent_standards.py tests/repository/test_tracked_hook_candidate.py tests/repository/test_hosted_validation_workflow.py -q`
Expected: PASS. Temporarily change the local contract target back to `ci`, confirm the lane-selection and checker tests fail, restore `commit-gate`, and rerun.

- [x] **Step 20: Commit the functional lane migration and predecessor retirement**

Before this commit, verify the complete diff for Tasks 1-4 and delete `.agents/plans/2026-12-26-resource-closeout-review-fixes.md` after confirming its full scope is complete in current source and merged history. Stage the runtime, lane, marker, hook, contract, checker, tests, and predecessor deletion together. This intentionally avoids paying the old full hook for several intermediate commits; because the hook is candidate-owned, this migration commit itself should already exercise the new fast lane.

Run the commit normally without `--no-verify` and record wall-clock timing in the session, not in the repository:

```bash
git add <intended-paths>
git commit -m "Implement fast commit validation lane"
```

Expected: the candidate hook selects `commit-gate`, runs no integration-marked or shipping tests, preserves marketplace freshness validation, and completes substantially faster than the 114.558s baseline. If it still selects `ci`, stop and fix the adapter rather than treating the commit as evidence.

### Task 5: Cost-model-aware standard, certification, and repository guidance

**Files:**
- Modify: `skills/tracked-repo-hooks/references/standard.md`
- Modify: `skills/tracked-repo-hooks/SKILL.md`
- Modify: `skills/tracked-repo-hooks/tests/evaluator-only/adoption-scenarios.md`
- Modify: `skills/tracked-repo-hooks/assets/workflows/github-actions-hosted-gate.yml` only where names or wording assert universal local completeness
- Modify: `skills/tracked-repo-hooks/assets/targets/repository_gate.py` only where wording asserts the hook itself must always be complete
- Modify: `skills/tracked-repo-hooks/tests/assets/test_bus_target.py` and related asset tests if their semantics change
- Create: `skills/tracked-repo-hooks/tests/assets/test_lane_policy_standard.py`
- Modify: `.agents/contracts/standards-certification.md`
- Modify: `.agents/doctrine/tools.md`, `.agents/doctrine/codex-marketplace.md`, `.agents/doctrine/codex-plugins.md`, `.agents/doctrine/custody-and-marketplace-doctrine.md`, `.agents/doctrine/non-repo-locations-policy.md`, and `.agents/doctrine/skill-standards-policy.md` where repository-owned commands name `py -3` or the old hook behavior
- Modify: `.agents/docs/distribution.md`
- Modify: `.agents/playbooks/testing.md`, `.agents/playbooks/marketplace-generation.md`, `.agents/playbooks/skill-authoring.md`, and `.agents/playbooks/repo-doctrine.md`
- Modify: `.agents/runbooks/code-review.md` and `.agents/runbooks/implementing.md` where command guidance changed
- Modify: `tools/README.md` and `README.md` where repository commands name `py -3` or the old hook behavior
- Modify: `skills/using-superpowers-plus/tests/pressure/pressure-scan-decisions.json` only where current source text intentionally changes scanned repository guidance

**Interfaces:**
- Consumes: the implemented lane contract and the hosted free/paid CI lane handoff preserved in this plan.
- Produces: a portable standard that separates universal candidate/merge invariants from repository-certified local hook depth.

- [x] **Step 21: Write failing semantic standard tests**

Create `skills/tracked-repo-hooks/tests/assets/test_lane_policy_standard.py` with tests named:

```python
def test_standard_separates_universal_candidate_invariants_from_local_depth_policy()
def test_standard_describes_free_and_paid_ci_pairings_without_inferring_hook_depth()
```

The first test reads `references/standard.md` with whitespace normalization and asserts the universal invariant set names exact-candidate validation, non-mutation, exact-head hosted full validation, clear prerequisites, cheap-first ordering within the selected lane, explicit repair/recheck, and no hook bypass, while also asserting that local hook depth must be an explicit certified policy. The second asserts the standard includes both the public/free-minute and private/paid-minute policy examples, says a fast-commit local profile may pair with guaranteed early hosted validation, says a fuller local profile may protect scarce paid minutes, and says free/paid lane names describe runner-spend timing rather than automatically implying hook depth.

Update `test_bus_target.py` only if the optional target's help wording still claims the local hook itself must always be complete. Run:

```bash
py -3.12 -m pytest skills/tracked-repo-hooks/tests/assets/test_lane_policy_standard.py skills/tracked-repo-hooks/tests/assets/test_bus_target.py -q
```

Expected: FAIL against the old standard wording before editing it.

- [x] **Step 22: Revise the portable tracked-hook standard and skill guidance**

Rewrite the pledge and required implementation so the universal requirements are exact-candidate validation, non-mutation, clear prerequisites, cheap-first ordering within the selected lane, no hook bypass, explicit repair/recheck, and a complete exact-head hosted merge gate. State that the repository must declare and certify its local hook depth. Include the public/free-minute and private/paid-minute examples as policy pairings, not automatic inference.

Update `SKILL.md`, evaluator-only adoption scenarios, workflow/target wording, and tests consistently. Do not erase the candidate-preserving starter behavior; the starter hook can remain lane-agnostic because it delegates the repository-owned gate command.

- [x] **Step 23: Update repository certification and local guidance honestly**

In `.agents/contracts/standards-certification.md`, revise `tracked-validation-hook` to state:

- this repository currently pairs the public/free-minute hosted lane with a fast-commit local hook profile;
- local always-on checks are Python/tool determinism, line endings/whitespace, changed Python lint/format, cheap structural validation, marketplace freshness, and measured fast tests;
- deferred-to-hosted checks are expensive CLI/script validation, integration Git/hook tests, and shipping/package tests;
- `ci --check` remains the explicit complete local gate for pre-push confidence and hosted reproduction;
- the exact-head hosted full run is merge evidence and a metadata-only skipped workflow is not evidence.

Update command documentation to use the repository wrappers or `py -3.12` for repository-owned commands. Do not rewrite portable skill documentation that intentionally uses a generic Python 3 runtime. Update test-lane guidance so `tests-fast`, `tests-integration`, and `tests-shipping` are the canonical lane names, while `tests-build` and `tests-repository` remain focused compatibility suites.

- [x] **Step 24: Run focused standards, documentation, and skill tests**

Run at minimum:

```bash
py -3.12 -m pytest tests/repository/test_agent_standards.py tests/repository/test_validation_lanes.py tests/repository/test_test_lanes.py -q
py -3.12 -m pytest skills/tracked-repo-hooks/tests -q
py -3.12 tools/run.py validate-fast --check
```

Expected: PASS. Fix semantic inconsistencies rather than weakening assertions to match old wording.

- [x] **Step 25: Regenerate and commit the standard and guidance revision**

Run `py -3.12 tools/run.py marketplace --apply` after the canonical tracked-hook skill edits, inspect the generated diff for unexpected churn, and commit the tracked-hook standard, skill guidance, certification, repository guidance, focused test updates, and generated marketplace output as one marketplace-fresh semantic revision. Record the commit SHA locally for the later pin update. The hook would otherwise correctly reject the commit as stale marketplace output.

### Task 6: Regeneration, pin update, verification, review, and completion

**Files:**
- Modify: generated files under `dist/` only through the canonical marketplace target
- Modify: `.agents/contracts/operating-standards.json`
- Modify: `tools/check_agent_standards.py` and `tests/repository/test_agent_standards.py` for the revised immutable tracked-hook pin
- Modify: `.agents/plans/2026-12-26-commit-hook-fast-lane.md` for accurate task status

**Interfaces:**
- Consumes: the final semantic standard commit SHA from Task 5, or the latest commit that touches `skills/tracked-repo-hooks/references/standard.md` if review changes it.
- Produces: generated marketplace output, an updated self-referential tracked-hook pin, verified lane behavior, and a reviewed branch ready for publication handoff.

- [x] **Step 26: Confirm or refresh marketplace output**

Run: `py -3.12 tools/run.py marketplace --check`
Expected: PASS if Task 5 already generated the final output. If review or correction changed any canonical marketplace source after that commit, run `py -3.12 tools/run.py marketplace --apply` instead, inspect the generated diff for unexpected churn, and include the refreshed output in the correction.

- [x] **Step 27: Update the immutable standard pin**

Identify the newest branch commit whose tree contains the final revised `skills/tracked-repo-hooks/references/standard.md`. Update `.agents/contracts/operating-standards.json`, `HOOK_SOURCE_COMMIT` in `tools/check_agent_standards.py`, and any test fixture expectations to that full commit SHA. Confirm:

```bash
git show <pinned-sha>:skills/tracked-repo-hooks/references/standard.md
```

contains the cost-model-aware lane language. If review later changes the standard, move the pin to the newer final standard commit instead of pinning superseded wording.

- [x] **Step 28: Run complete verification before the final commit**

Run focused tests, then the explicit complete local gate:

```bash
py -3.12 -m pytest tests/repository/test_python_runtime.py tests/repository/test_validation_lanes.py tests/repository/test_test_lanes.py tests/repository/test_agent_standards.py tests/repository/test_tracked_hook_candidate.py tests/repository/test_hosted_validation_workflow.py -q
py -3.12 -m pytest skills/tracked-repo-hooks/tests -q
py -3.12 tools/run.py ci --check
```

Expected: PASS. The complete gate may take minutes because it includes integration and shipping lanes. Do not run this immediately before every ordinary commit during future normal work; it is appropriate here because this slice changes the complete gate itself.

Also run one timing-enabled real hook invocation or commit and inspect ordered per-target durations. Confirm integration and shipping targets are absent from the local hook lane. Keep measurements in the session or PR discussion; do not commit timing receipts.

- [x] **Step 29: Inspect the complete diff and obtain independent review**

Inspect `git status`, `git diff --check`, and the full branch diff. Use the repository review runbook and a fresh reviewer for the complete branch. Require review of:

- lane membership and duplicate/missing test coverage;
- Python 3.12 bootstrap behavior and wrong-interpreter failure modes;
- candidate preservation and hosted/local contract selection;
- cost-model-aware standard semantics and the public/private distinction;
- self-referential pin correctness;
- generated output ownership;
- accidental scope creep into hosted trigger policy.

Fix actionable findings and re-review the corrected diff when required.

- [x] **Step 30: Mark the plan accurate and commit final implementation**

Update checkboxes and status from witnessed evidence. Stage source, tests, certification, generated output, pin updates, and this plan. Commit normally without `--no-verify`. The local hook for this commit must use the fast lane; if it does not, stop and fix the regression before publication handoff.

## Publication handoff

Publication is handoff evidence rather than an implementation task that keeps this plan open. Push `commit-hook-performance`, create a non-draft PR to `main`, verify the remote head SHA equals local HEAD, wait for hosted checks on that exact SHA, and report the PR URL, head SHA, local validation evidence, observed fast-hook timing, review result, hosted check result, and retained limitations. Do not merge unless the user separately authorizes it.

## Plan self-review notes

- Spec coverage: fast candidate lane, hosted complete gate, explicit local full gate, marketplace freshness, measured test tiers, Python determinism, instrumentation, standard/certification updates, regeneration, and exclusion of affected-file selection each have owning tasks.
- The first functional migration is intentionally one commit because intermediate commits would pay the old two-minute complete hook without providing independently useful lane semantics. Subsequent semantic and final commits are smaller.
- `pytest-xdist` and parallelism are deliberately absent: measured cost is lane membership, not insufficient concurrency within the fast lane.
