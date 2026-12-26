# Resource Closeout Review Fixes Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use subagent-driven-development or executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Close the two reviewer-strong findings in merged PR #357 by making explicit pause closeout reachable and by protecting the cleanup-custody runtime-inventory contract at repository composition level.

**Architecture:** Keep the portable pause decision procedure in `skills/finishing-a-development-branch/`, with semantic instruction-contract coverage in its shipped tests. Keep cross-skill custody coverage outside the shipped superpowers-plus package in a repository-level test that reads canonical `cleanup-custody` source. Update the intentional upstream-divergence record and regenerate marketplace outputs from canonical source.

**Tech Stack:** Markdown skill instructions, Python pytest instruction-contract tests, marketplace generation tooling.

**Execution Strategy:** `executing-plans` - the user explicitly directed this agent to work the small follow-up PR end to end, and the pause wording, tests, divergence record, and generated outputs are tightly coupled.

**Status:** completed-awaiting-retirement.

**Spec:** reviewer-strong findings on merged PR #357: (1) the claimed pause closeout was unreachable for an ordinary pause request and conflicted with the incomplete/failing-work gates; (2) periodic-inventory routing was not tested against canonical `cleanup-custody`. Interpreted against the original approved resource-closeout requirements preserved in git history at `daf42578c58aa98840deb57291c775bb3e94cb13:.agents/plans/2026-12-26-finishing-resource-closeout.md`.

## Global Constraints

- Keep worktree deletion and runtime-resource cleanup separate.
- Do not weaken never-committed-file protection or repository-owned worktree removal hooks.
- A closeout-only pause must not integrate, publish, retire, delete, or discard the branch or worktree.
- Failing tests or incomplete work must not be used as a reason to leave unused session-owned runtime resources running when the human explicitly asked to pause; active tests and processes remain dependency checks.
- Keep repository-level composition tests outside the shipped superpowers-plus skill test package.
- Preserve the rule that broader inventory is non-gating and does not authorize cross-session cleanup or broad pruning.
- Update the intentional upstream-divergence living record in the same change.

## Review Focus

- A user explicitly says "pause here" before integration is chosen; the agent performs scoped resource closeout without presenting the integration menu.
- Work is incomplete or tests are failing; closeout still stops unused owned resources while active tests or processes block stopping their dependencies.
- The pause path is not misread as authority to delete files, remove a worktree, or discard a branch.
- The shipped skill test remains package-local even though the broader custody contract belongs to another plugin.
- Deleting the `cleanup-custody` runtime-inventory section causes a repository-level test failure.

## Plan ingress

The base is current `origin/main` at `daf42578c58aa98840deb57291c775bb3e94cb13`. `.agents/plans/2026-12-26-finishing-resource-closeout.md` is marked `completed-awaiting-retirement`; its full scope shipped in merged PR #357, its durable rules live in canonical skills, tests, divergence documentation, and generated marketplace surfaces, and no inbound tracked references were found. Retire that predecessor artifact in this slice's first commit. Preserve active, mixed, or uncertain artifacts.

## Approved Requirements

- Add an explicit closeout-only pause path that runs before or independently of the integration menu when the human asks to pause.
- Make clear that this path does not integrate, publish, retire, delete, or discard the branch or worktree.
- Reconcile the pause path with the existing complete-work and green-test gates without weakening normal integration protection.
- Keep the shipped skill behavior tests package-local.
- Add repository-level coverage that reads canonical `skills/cleanup-custody/SKILL.md` and verifies ownership classification, non-gating, cross-session authorization, and broad-pruning prohibitions.
- Demonstrate the new tests can fail for the behavior they cover.
- Update the Superpowers+ upstream-divergence living document and regenerate generated outputs through repository tooling.

---

### Task 1: Failing instruction-contract and composition tests

**Files:**
- Modify: `skills/finishing-a-development-branch/tests/behavior/test_resource_closeout_contract.py`
- Create: `tests/repository/test_resource_closeout_composition.py`

**Interfaces:**
- Consumes: canonical `skills/finishing-a-development-branch/SKILL.md`, `references/resource-closeout.md`, and `skills/cleanup-custody/SKILL.md`.
- Produces: semantic pytest coverage that fails before the pause control-flow correction and fails if the custody runtime-inventory section is removed.

- [x] **Step 1: Write the failing tests**

Add a test named:

```python
def test_explicit_pause_has_closeout_only_path_independent_of_integration_menu()
```

Use whitespace-normalized text and the existing Markdown-section helper. Assert that a closeout-only pause section exists before the normal verification or integration flow, names an explicit human pause request, keeps the integration menu out of that path, forbids integration/publication/retirement/deletion/discard authority, and makes clear that failing tests or incomplete work do not block scoped closeout while active tests and processes remain dependency checks.

Create the repository composition test with a test named:

```python
def test_cleanup_custody_owns_periodic_runtime_inventory_contract()
```

Read canonical `skills/cleanup-custody/SKILL.md`, extract the `Runtime-resource inventory` section, and assert verified ownership, current dependency, evidence value, retention trigger, non-gating of unrelated branch work, explicit assignment and authorization for broader reconciliation, the cross-session boundary, and rejection of broad pruning as scoped cleanup.

- [x] **Step 2: Run tests to verify the pause test fails**

Run: `py -3 -m pytest skills/finishing-a-development-branch/tests/behavior/test_resource_closeout_contract.py tests/repository/test_resource_closeout_composition.py -q`
Expected: the pause-control-flow test fails because no closeout-only pause path exists. The custody composition test may pass because the prior slice already added the inventory language.

- [x] **Step 3: Demonstrate custody composition red behavior**

Temporarily remove only the `Runtime-resource inventory` section from canonical `skills/cleanup-custody/SKILL.md` in a shell command that restores the file afterward, run the new repository test, and confirm it fails. Do not commit the temporary mutation or its output.

### Task 2: Implement the closeout-only pause path and divergence record

**Files:**
- Modify: `skills/finishing-a-development-branch/SKILL.md`
- Modify: `src/plugin-definitions/superpowers-plus/files/references/upstream-divergence.md`

**Interfaces:**
- Consumes: Task 1's pause-control-flow assertions.
- Produces: a portable closeout-only pause route while preserving the existing completed-work integration flow.

- [x] **Step 4: Implement the pause path**

In `SKILL.md`, qualify the existing `do_not_use_when` incomplete/failing gates so they gate integration or finishing rather than an explicit closeout-only pause. Add a distinct `Closeout-only pause` section before `Step 1: Verify Tests` that applies when the human explicitly asks to pause without integrating, publishing, retiring, or discarding. Require honest branch/status/test-state reporting, forbid the integration menu in that path, run Step 6 closeout, and state that the path does not integrate, publish, retire, delete, or discard. Make clear that active requests, processes, and tests remain dependencies under the closeout reference. Keep Option 3 as the completed-work keep-as-is integration choice.

Update the upstream-divergence detailed section only enough to record the explicit closeout-only pause control-flow distinction.

- [x] **Step 5: Run focused tests to verify they pass**

Run: `py -3 -m pytest skills/finishing-a-development-branch/tests/behavior/test_resource_closeout_contract.py tests/repository/test_resource_closeout_composition.py -q`
Expected: PASS.

### Task 3: Regenerate marketplace output

**Files:**
- Modify generated outputs under `dist/` only through `py -3 tools/run.py marketplace --apply`

**Interfaces:**
- Consumes: Task 2's canonical skill and divergence updates.
- Produces: current generated install copies.

- [x] **Step 6: Regenerate and inspect output**

Run: `py -3 tools/run.py marketplace --apply`
Expected: generated `dist/plugins/superpowers-plus/skills/finishing-a-development-branch/` and `dist/plugins/superpowers-plus/references/upstream-divergence.md` reflect canonical source. Inspect the diff for generator-only or unexpected churn before staging.

### Task 4: Review, validate, and publish

**Files:**
- Modify: implementation files only if review findings require correction
- Modify: `.agents/plans/2026-12-26-resource-closeout-review-fixes.md` for accurate task status

**Interfaces:**
- Consumes: complete canonical and generated diff.
- Produces: reviewed branch and accurate completion state; PR publication, exact head proof, and hosted checks are handoff evidence.

- [x] **Step 7: Run validation and inspect the diff**

Run the focused tests and `py -3 tools/run.py ci --check` after regeneration. Inspect `git status`, `git diff --check`, and the complete source diff against the approved requirements.

- [x] **Step 8: Obtain independent review**

Use the repository review runbook and available reviewer lens or fresh reviewer subagent for the full branch diff. Require review of pause control flow, incomplete/failing-work boundaries, uncommitted-file and worktree protections, test quality, package-local versus repository-level custody, divergence documentation, marketplace output, and scope. Fix actionable findings and re-review the corrected diff.

- [x] **Step 9: Mark this plan complete and commit through the tracked hook**

Update checkboxes and status from witnessed evidence. Stage the intended source, tests, divergence record, generated output, plan, and predecessor-artifact retirement. Commit without bypassing the hook.

## Publication handoff

Publication is handoff evidence rather than an implementation task that keeps this completed plan open. Push `resource-closeout-review-fixes`, create a non-draft PR to `main`, verify the remote head SHA equals local HEAD, wait for hosted checks on that exact SHA, and report the PR URL, head SHA, local validation evidence, review result, hosted check result, and retained limitations. Do not merge unless the user separately authorizes it.
