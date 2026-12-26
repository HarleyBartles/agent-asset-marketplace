# Finishing Resource Closeout Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use subagent-driven-development or executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make scoped session runtime-resource closeout a normal part of branch completion and PR handoff without weakening worktree or uncommitted-file protections.

**Architecture:** Keep the portable decision procedure in `skills/finishing-a-development-branch/`, with detailed runtime-resource guidance in a new reference and concise integration points in `SKILL.md`. Record the intentional Superpowers+ divergence in the plugin living document, route broader periodic inventory to `cleanup-custody`, and regenerate all marketplace outputs from canonical source.

**Tech Stack:** Markdown skill instructions, Python pytest instruction-contract tests, YAML metadata, marketplace generation tooling.

**Execution Strategy:** `executing-plans` - inline implementation is appropriate because the documentation, tests, divergence record, and generated outputs are tightly coupled and the user explicitly directed end-to-end execution in this session.

**Status:** completed-awaiting-retirement.

**Spec:** User-approved task text in the current conversation, reproduced as the approved requirements below; no separate specification artifact is required for this single-skill slice.

## Global Constraints

- Keep worktree deletion and runtime-resource cleanup separate.
- Existing protections for uncommitted files must continue to apply when removing a worktree; preserving those files must not require keeping an idle container running.
- Preserve the existing repository hook behavior and avoid duplicating repository-specific cleanup commands in the portable skill.
- Do not prescribe Docker for projects that do not use it.
- Do not clean another session's resources unless explicitly assigned and authorized to reconcile them.
- Never use broad pruning as a substitute for scoped cleanup.
- Respect explicit user instructions and existing repository or platform ownership rules.
- Do not make cleaning every other session's environment a prerequisite for starting work or finishing an unrelated branch.
- Update the intentional divergence living record for upstream `obra/superpowers` in the same change.

## Review Focus

- A retained worktree with uncommitted files still releases unused session-owned runtime resources.
- Work performed in the main checkout receives the same closeout as work in a linked worktree.
- A service can be stopped while its data is preserved for assessment or evidence export.
- A retained resource has an owner, specific purpose, and finite release or recheck trigger.
- An agent under time pressure might use broad pruning or clean another session's resources; the guidance must forbid both.

## Plan ingress

The base is current `origin/main` at `9ed001ed549d2ece2587672773305d3c5e8c606f`. Two predecessor artifacts are eligible for retirement: `.agents/plans/2026-10-08-gitflow-semver-standards.md` and `.agents/plans/2026-10-08-worktree-default-branch.md` are marked complete, their full scope is present in current main, their durable rules live in canonical skills, tests, doctrine, and generated marketplace surfaces, and no inbound tracked references were found. Retire them in this slice's first commit. `.agents/plans/2026-12-13-repo-owned-worktree-lifecycle-hooks.md` is merged in PR #353 but its independent-review evidence is not visible enough for confident semantic retirement, so preserve it rather than expanding this slice. Preserve active, mixed, or uncertain artifacts.

## Approved Requirements

- At PR handoff, after integration, and when otherwise finishing or pausing a development slice, require the agent to account for resources it created or explicitly owns.
- Identify session-owned containers, services, temporary databases, volumes, and other significant runtime resources using repository or platform ownership mechanisms.
- Check active requests, processes, tests, and other dependencies before stopping a resource.
- Stop unused session-owned services promptly, even when the worktree remains for PR feedback or contains files that must be preserved.
- Preserve data while its purpose is assessed. Export worthwhile evidence to the repository's designated evidence location and verify it before deleting the source.
- Use repository-provided, identity-verified cleanup hooks or procedures to remove disposable resources.
- Report retained resources with their owner, specific purpose, and finite release or recheck trigger. "Might be useful" is not sufficient.
- Apply the resource closeout whether work occurred in a main checkout or a linked worktree.
- Clearly distinguish stopping a service from deleting its data.
- Define a concrete closeout outcome for cleaned resources and retained exceptions.
- Cover PR handoff, merged or integrated work, a retained worktree, and work in the main checkout.
- Place broader periodic inventory in the appropriate existing skill or workflow if it does not belong in this one.
- Update relevant skill tests or supporting documentation and demonstrate new behavioral tests can fail for the behavior they cover.

---

### Task 1: Failing instruction-contract tests

**Files:**
- Create: `skills/finishing-a-development-branch/tests/behavior/test_resource_closeout_contract.py`

**Interfaces:**
- Consumes: canonical `skills/finishing-a-development-branch/SKILL.md`, `references/resource-closeout.md`, and `skills/cleanup-custody/SKILL.md`.
- Produces: pytest helpers that normalize Markdown text and assert topic coverage without pinning exact line numbers or full prose.

- [x] **Step 1: Write the failing tests**

Write pytest tests named:

```python
def test_closeout_is_a_distinct_step_before_workspace_cleanup()
def test_closeout_applies_to_pr_handoff_pause_integration_and_main_checkout()
def test_closeout_requires_scoped_ownership_dependency_checks_and_retention_outcomes()
def test_closeout_separates_stopping_services_from_data_deletion_and_file_protection()
def test_closeout_forbids_broad_pruning_and_unauthorized_cross_session_cleanup()
def test_periodic_inventory_is_routed_without_gating_unrelated_branch_work()
```

Use whitespace-normalized lowercase text and section-aware assertions. Assert semantic requirements such as `owner`, `purpose`, `finite`, `recheck`, `active requests`, `uncommitted files`, `main checkout`, `stopping`, `deleting data`, `another session`, and the absence of generic prune commands. Do not assert a full paragraph verbatim.

- [x] **Step 2: Run tests to verify they fail**

Run: `py -3 -m pytest skills/finishing-a-development-branch/tests/behavior/test_resource_closeout_contract.py -q`
Expected: FAIL because `references/resource-closeout.md` and the new closeout step do not exist. Record the failing output in the implementation notes, not as a permanent receipt.

### Task 2: Implement resource closeout guidance

**Files:**
- Modify: `skills/finishing-a-development-branch/SKILL.md`
- Create: `skills/finishing-a-development-branch/references/resource-closeout.md`
- Modify: `skills/finishing-a-development-branch/agents/openai.yaml`
- Modify: `skills/cleanup-custody/SKILL.md`

**Interfaces:**
- Consumes: Task 1's behavioral assertions.
- Produces: a portable closeout procedure that `SKILL.md` routes agents through before integration handoff or pause, while worktree removal remains a separate later decision.

- [x] **Step 3: Implement the reference and integration points**

Add `references/resource-closeout.md` with sections for scope and ownership, dependency checks, stop versus data deletion, evidence export and verification, repository hooks or procedures, retained exceptions, cross-session boundaries, and closeout reporting. Use repository or platform ownership mechanisms as the authority. Keep commands conceptual unless they are generic read-only examples; do not prescribe Docker.

In `SKILL.md`, add a distinct `Step 6: Close Out Session Resources` before workspace cleanup, renumber the existing workspace cleanup step and internal references, and make Option 2 PR handoff, Option 3 keep-as-is, post-integration retirement, discard handling, and main-checkout completion all perform or explicitly report the closeout. Preserve the exact never-committed-file protections and the existing `remove_worktree.py` repository hook behavior.

Update `agents/openai.yaml` discovery copy only enough to expose the added closeout responsibility. Add a concise `cleanup-custody` note making broader periodic runtime-resource inventory a scoped custody activity, not a prerequisite for unrelated branch work.

- [x] **Step 4: Run tests to verify they pass**

Run: `py -3 -m pytest skills/finishing-a-development-branch/tests/behavior/test_resource_closeout_contract.py -q`
Expected: PASS, 6 passed.

### Task 3: Record upstream divergence and regenerate marketplace output

**Files:**
- Modify: `src/plugin-definitions/superpowers-plus/files/references/upstream-divergence.md`
- Modify generated outputs under `dist/` only through `py -3 tools/run.py marketplace --apply`

**Interfaces:**
- Consumes: Task 2's canonical skill behavior.
- Produces: current intentional-divergence documentation and generated install copies.

- [x] **Step 5: Update the living divergence record**

In the `finishing-a-development-branch` row and detailed section of `upstream-divergence.md`, record that Superpowers+ now intentionally separates scoped session runtime-resource closeout from worktree deletion, applies it to PR handoff and main-checkout work, preserves uncommitted-file protection, forbids broad pruning and unauthorized cross-session cleanup, and routes broader periodic inventory outside this skill. Keep the entry semantic rather than a textual diff log.

- [x] **Step 6: Regenerate and inspect output**

Run: `py -3 tools/run.py marketplace --apply`
Expected: generated `dist/plugins/superpowers-plus/skills/finishing-a-development-branch/` and `dist/plugins/superpowers-plus/references/upstream-divergence.md` reflect canonical source, plus any plugin carrying `cleanup-custody` is refreshed. Inspect the diff for generator-only or unexpected churn before staging.

### Task 4: Review, validate, and publish

**Files:**
- Modify: implementation files only if review findings require correction
- Modify: `.agents/plans/2026-12-26-finishing-resource-closeout.md` for accurate task status

**Interfaces:**
- Consumes: complete canonical and generated diff.
- Produces: reviewed branch and accurate completion state; PR publication, exact head proof, and hosted checks are handoff evidence.

- [x] **Step 7: Run focused validation and inspect the diff**

Run the behavior tests and `py -3 tools/run.py ci --check` after regeneration. Inspect `git status`, `git diff --check`, and the complete source diff against the approved requirements.

- [x] **Step 8: Obtain independent review**

Use the repository review runbook and available reviewer lens or fresh reviewer subagent for the full branch diff. Require review of ownership boundaries, uncommitted-file protection, stop-versus-delete semantics, test quality, divergence documentation, marketplace output, and scope. Fix actionable findings and re-review the corrected diff.

- [x] **Step 9: Mark this plan complete and commit through the tracked hook**

Update checkboxes and status from witnessed evidence. Stage the intended source, tests, divergence record, generated output, plan, and predecessor-artifact retirements. Commit without bypassing the hook.

## Publication handoff

Publication is handoff evidence rather than an implementation task that keeps this completed plan open. Push `finishing-resource-closeout`, create a non-draft PR to `main`, verify the remote head SHA equals local HEAD, wait for hosted checks on that exact SHA, and report the PR URL, head SHA, local validation evidence, review result, hosted check result, and retained limitations. Do not merge unless the user separately authorizes it.
