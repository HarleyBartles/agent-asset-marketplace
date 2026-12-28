# Commit hook fast lane and hosted full gate

Status: approved by the user on 2026-12-26.

## Purpose

Agents avoid committing in this repository because the tracked commit hook is known to take more than two minutes. That behavior is worse than the defect latency the hook is meant to prevent: work accumulates in large uncommitted batches, validation becomes less focused, and the hook trains agents to defer integration.

The approved direction is to split validation by feedback lane. The commit hook becomes a fast, candidate-preserving lane for common early mistakes. Hosted CI remains the complete merge gate on the exact proposed head. A complete local gate remains explicitly available, but is no longer paid for on every commit.

Marketplace freshness is intentionally part of the commit hook. Regenerating marketplace output is normal repository work when source changes. If the staged candidate is stale, the hook should reject it with the exact regeneration repair command rather than allowing hosted CI to be the first reminder.

## User decisions and constraints

- Measure first. Do not invent a numeric latency budget before instrumenting the real hook path.
- Revisit the current pledge that local commit and hosted CI both run the complete gate.
- The repository is public; protecting hosted runner minutes is not a reason to duplicate the full gate locally.
- Raw waiting is the pain to reduce first.
- Commits have all shapes: docs, focused source, generated updates, and broad marketplace work.
- `Z:` is a local Windows dev drive on the same NVMe as `C:`; do not treat remote filesystem latency as the explanation.
- The hook may parallelize independent checks, but parallelism is an implementation technique, not the design goal.
- Slow application/integration-style tests do not belong in a commit hook merely because they are tests. Fast unit-tier tests do.

## Existing behavior and measured evidence

The active hook is `githooks/pre-commit` through `core.hooksPath=githooks`. It snapshots the candidate index into a disposable clone, materializes every tracked file, and invokes the declared complete check command: `py -3 tools/run.py ci --check`.

The `ci` target currently resolves a sequential dependency order: normalize, lint, format, validate, repo-standards, inventory, marketplace, tests-build, tests-repository, and tests-shipping. Marketplace depends on inventory. There is no pytest parallelism dependency installed.

A no-change direct invocation of the hook on 2026-12-26 exited after **186.362 seconds**. It had not completed the full gate: it reached `tests-build` and failed because the hook path eventually invoked `/usr/bin/python3`, which did not have `pytest`. That is both a latency measurement and a determinism defect. The failure also showed that output order is not a reliable timing source because child output and buffered parent output interleave misleadingly.

Focused direct target timings in the isolated worktree, not inside the hook's disposable clone, were:

| Target | Wall clock |
| --- | ---: |
| normalize | 0.633s |
| lint | 0.192s |
| format | 0.202s |
| validate | 10.929s |
| repo-standards | 4.621s |
| inventory | 0.287s |
| marketplace | 4.413s |
| tests-build | 2.789s |
| tests-repository | 61.314s |
| tests-shipping | 17.665s |

These direct timings are not a complete critical-path model. They omit candidate materialization, isolated-checkout behavior, Python-environment selection, cache differences, and hook orchestration overhead. They are still enough to show that `tests-repository` is the largest measured suite and that the mechanical checks are close to free. The specification therefore requires timestamped isolated-hook measurement before implementation choices claim a critical path.

The current test directory names do not define speed tiers. `tests-repository` includes integration-style subprocess, Git, hook, and filesystem scenarios. `tests-shipping` includes packaged-product verification. `tests-build` is currently much cheaper, but directory name alone must not become the correctness contract.

## Approaches considered

### Optimize the existing complete gate

Keep the current pledge that every local commit runs every check, then parallelize independent checks and reduce filesystem work. This preserves existing semantics but has a poor ceiling. Even a perfectly scheduled complete gate still pays for integration and shipping validation on every docs or focused-source commit.

### Tiered dependency-aware validation

Keep a larger local gate but select work from changed files and dependency metadata. This could preserve more local coverage, but the first implementation would depend on fragile ownership mapping. Incorrect selection can create false confidence, and the complexity arrives before the simpler lane split has been measured.

### Fast commit lane plus hosted full gate

Run only measured early-value checks in the commit hook. Hosted CI runs the complete gate on the exact PR head before merge. This is the selected approach because it directly restores small-commit behavior, matches the public-repository cost model, and keeps enforcement at merge time. Its cost is a deliberate change to the current local-full-gate pledge and the need to define lane membership honestly.

## Lane contract

### Commit hook: fast candidate lane

The hook remains candidate-preserving. It validates the staged candidate or the committed candidate supplied by Git; it does not mutate maintained files, repair generated output, or stage paths. Failures identify the owning check, an exact repair or diagnostic command, and a focused recheck where one exists.

The initial fast lane contains:

- line-ending and whitespace checks;
- changed-file Python lint and format checks;
- deterministic Python/tool resolution checks needed to make the lane itself reliable;
- marketplace inventory, build, manifest, and freshness validation, because stale generated output is a common agent error and the measured direct cost is small;
- an explicit fast unit test tier defined by behavior and measured cost, not merely by directory name;
- structural validators only when measurements show that their early-failure value justifies their cost.

Independent fast-lane checks may run concurrently when doing so reduces wall clock without hiding the first actionable failure or compromising candidate isolation. Parallel output must remain attributable to its owning check. Parallelism must not make slow integration or shipping tests part of the hook.

### Hosted CI: complete merge gate

Hosted CI runs the complete repository gate on the exact proposed head. It includes every commit-lane check plus integration, repository behavior, shipping, packaged-output, and end-to-end hook validation. Passing a partial local hook is never merge evidence. The exact-head hosted green run remains required under the repository's process-controlled merge model.

This design assumes the hosted CI lane work already in progress lands or is reconciled so public-repository validation starts early enough to be useful. This specification does not own trigger/event policy; it owns the local/complete validation split.

### Explicit local full gate

The complete gate remains available as a documented local command for pre-push confidence, diagnosis, and CI reproduction. It is not required for every commit. Focused targets also remain independently callable so repair/recheck loops do not degenerate into full-gate repetition.

## Test tiering contract

Tests are assigned to lanes by behavior, isolation, and measured cost:

- **Fast/unit lane:** deterministic, isolated, no network, no nested hook execution, no broad repository generation, no reliance on machine-specific state, and suitable for a measured fast-lane budget.
- **Integration lane:** Git/worktree/subprocess/hook behavior, multi-step filesystem scenarios, slower repository behavior, and tests whose value depends on realistic end-to-end integration.
- **Shipping/package lane:** packaged marketplace output, install closure, and other complete-product verification.

The implementation may use explicit pytest markers, suite layout, or a repository-owned registry, but the lane contract must be executable and tested. If true unit tests are currently trapped inside slow integration suites, split or mark them rather than exiling them wholesale. Slow tests may also be decomposed when a fast assertion can be separated from expensive setup.

Affected-file test selection is excluded from the first iteration. It can be reconsidered after lane measurements exist and only if dependency selection can be proved correct.

## Measurement and instrumentation contract

Before or alongside implementation, the hook and task runner must expose enough timing evidence to answer where wall clock goes in the real isolated candidate path. At minimum, measurements distinguish:

- candidate snapshot and disposable-clone setup;
- candidate materialization;
- each declared or scheduled check;
- pytest collection versus test execution where practical;
- mutation detection and cleanup;
- Python/tool selection and subprocess startup overhead.

Timing output must be ordered or timestamped so buffered parent output cannot scramble the critical path. Development receipts are not committed; instrumentation or reproducible measurement commands are the durable output.

After the first instrumented runs, the repository may set a concrete fast-lane budget. Until then, the specification intentionally avoids a numeric target. The design constraint is directional: remove work whose cost is not justified by common early failure value, and parallelize only what remains.

## Python and platform determinism

The demonstrated `/usr/bin/python3` pytest failure is in scope. The hook, adapter, task runner, tests, and documentation must agree on how Python is selected on Windows and Linux. The selected interpreter must be the one whose prerequisites are validated or installed by repository setup. Missing prerequisites must fail clearly before expensive validation starts.

This does not require one hard-coded interpreter version for all time. It requires the gate to stop selecting different Python installations at different layers without proof that they satisfy the same requirements.

## Source and implementation scope

Expected source surfaces include:

- `githooks/pre-commit` and `tools/hook_gate_adapter.sh` for lane invocation and candidate handling;
- `tools/run.py` and `.agents/contracts/repo-standards-commands.json` for target/lane definitions;
- `pyproject.toml`, test suite layout or markers, and focused tests under `tests/` for test tiering;
- `.github/workflows/marketplace-validation.yml` only where the complete-gate invocation must name the new lane structure;
- `skills/tracked-repo-hooks/`, its references/assets/tests, and generated marketplace output for the revised standard;
- repository runbooks, certification, and contributor guidance that currently promise a complete local pre-commit gate;
- generated `dist` output through the canonical regeneration path.

The related hosted-cost-lane specification in the `hosted-ci-cost-lanes` worktree covers trigger and cost policy. If that slice lands first, this slice updates its complete-gate hook assumptions. If this slice lands first, that slice must reconcile its workflow evidence with the revised lane split.

## Verification design

Behavior tests must prove lane membership and execution order/concurrency semantics without becoming exact-text mirrors. Negative tests must prove that integration and shipping tests do not run in the fast commit lane, stale marketplace output rejects the hook with the regeneration repair command, and slow-test bypasses or lane misclassification are detected.

Hook integration tests must continue to prove candidate preservation, including unstaged and untracked work, mutation detection on success and failure, and validation of the exact candidate Git will commit. Python-resolution tests must cover the demonstrated wrong-interpreter failure mode where practical.

Any new performance or lane-classification test must be shown to fail when the implementation is mutated in the relevant way. No tautological timing tests and no committed benchmark receipts. Measurements are reproduced through commands or instrumentation, not preserved as stale evidence.

After implementation, verification includes focused tests, marketplace regeneration, the new commit hook on the real candidate, the explicit complete local gate where practical, and hosted CI green on the exact PR head.

## Exclusions and handoff

This change does not enable branch protection or a merge queue, make merge validation optional, move scratch off the local dev drive, add automatic hook repair, or treat pytest-xdist as a substitute for lane design. It does not initially implement affected-file validation, test impact analysis, or a universal task-scheduling framework. It does not migrate consumer repositories or installed plugin copies.

After user approval of this specification, the next stage is an implementation plan. The plan resolves exact lane names, target ownership, measurement instrumentation, test splitting/marking, parallelism boundaries, standard/certification updates, regeneration, and publication sequence against live source.
