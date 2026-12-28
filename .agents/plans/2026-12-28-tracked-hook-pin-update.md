# Tracked Hook Standard Pin Update Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use subagent-driven-development or executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Adopt the merged `tracked-validation-hook` definition by updating the repository pin and certification together, while retiring eligible completed planning artifacts at successor-slice ingress.

**Architecture:** Treat the current pin as authoritative until the subscription, checker, and certification can be updated as one coherent adoption change. Use the existing structural adoption tests as the behavioral control: the checker must reject a forged or stale pin and accept the merged immutable definition once all three records agree.

**Tech Stack:** JSON subscription records, Markdown certification and roadmap files, Python structural validation, pytest, and the repository tracked hook.

**Execution Strategy:** `executing-plans` - the user directly instructed this agent to proceed, and the pin, certification, checker, and artifact-retirement edits form one small tightly coupled compliance change.

**Status:** completed-awaiting-retirement

**Spec:** `.agents/specs/2026-12-28-tracked-hook-pin-update.md`

## Global Constraints

- Pin exactly `d3bcfff295747cc4187fa145f70e0b1ac7c79b26` for `tracked-validation-hook`.
- Do not change the standard text, workflow, hook, command contract, or generated marketplace output.
- Do not add a change-detector test that merely repeats the new SHA; use the existing behavioral checker tests.
- Preserve active or mixed planning artifacts, especially the portable-profile-sanity roadmap and design.
- Retire only artifacts whose full governed scope is complete and whose durable content is already promoted.
- Make retirement part of the first substantive implementation commit, not a cleanup-only PR.
- Use LF line endings for written files.

## Review Focus

- The pin must name a commit that actually contains the revised definition path; otherwise the subscription would be structurally valid but semantically false.
- The certification must not retain the transitional claim that the pin intentionally remains pre-slice.
- Removing completed child plans must not leave stale links in the active portable-profile-sanity roadmap.
- Completed artifact retirement must not remove active Slice 2/3 roadmap work or the active portable profile design.
- The structural checker is a mechanical control only; it must not be described as semantic certification.

---

### Task 1: Update the pin records and retire eligible successor-base artifacts

**Files:**
- Modify: `.agents/contracts/operating-standards.json`
- Modify: `.agents/contracts/standards-certification.md`
- Modify: `tools/check_agent_standards.py`
- Modify: `.agents/plans/portable-profile-sanity/roadmap.md`
- Delete: `.agents/plans/2026-12-26-commit-hook-fast-lane.md`
- Delete: `.agents/specs/2026-12-26-commit-hook-fast-lane-design.md`
- Delete: `.agents/plans/2026-12-26-hosted-ci-cost-lanes.md`
- Delete: `.agents/specs/2026-12-26-hosted-ci-cost-lanes-design.md`
- Delete: `.agents/plans/portable-profile-sanity/01-contract-foundation-whole-branch-timeboxing.md`
- Test: `tests/repository/test_agent_standards.py`

**Interfaces:**
- Consumes: merged definition `skills/tracked-repo-hooks/references/standard.md` at `d3bcfff295747cc4187fa145f70e0b1ac7c79b26` and the completed-artifact custody lifecycle.
- Produces: one coherent subscription pin, checker pin, and certification pin; no public interface is added.

- [x] **Step 1: Change only the subscription pin and witness the existing checker failure**

Edit `.agents/contracts/operating-standards.json` so the `tracked-validation-hook` source commit is `d3bcfff295747cc4187fa145f70e0b1ac7c79b26`, leaving every other pin unchanged. Run:

```bash
py -3.12 -m pytest tests/repository/test_agent_standards.py -q
```

Expected: failure because the structural checker still enforces the previous certified hook pin.

- [x] **Step 2: Align the checker and certification with the merged definition**

Update `HOOK_SOURCE_COMMIT` in `tools/check_agent_standards.py` to the same full commit. Update the `tracked-validation-hook` certification pin line to the same commit and revise its evidence sentence so it no longer says the pin intentionally remains pre-slice. Do not paste validation receipts into the certification.

- [x] **Step 3: Run the focused structural tests green**

Run:

```bash
py -3.12 -m pytest tests/repository/test_agent_standards.py -q
```

Expected: pass, including the checked-in pin resolution test and forged-pin rejection tests.

- [x] **Step 4: Retire eligible completed artifacts and clean inbound references**

Verify the three completed plans and two completed specifications named in the file list are present in the successor base and fully delivered. Delete those files. Preserve `.agents/plans/portable-profile-sanity/roadmap.md` and `.agents/specs/2026-12-26-portable-profile-sanity-design.md` because they govern active Slice 2/3 work. In the roadmap, record Slice 1 as completed without linking the retired plan file, add PR `#360`, and remove the stale note saying the PR field is intentionally blank.

- [x] **Step 5: Inspect for stale references and run focused validation**

Run:

```bash
grep -R "2026-12-26-commit-hook-fast-lane\|2026-12-26-hosted-ci-cost-lanes\|01-contract-foundation-whole-branch-timeboxing" -n . --exclude-dir=.git --exclude-dir=__pycache__ || true
py -3.12 tools/run.py repo-standards-fast --check
py -3.12 tools/run.py validate-fast --check
```

Expected: no stale references outside Git history or this slice's own active plan/spec; both validation targets pass.

- [x] **Step 6: Commit the implementation**

Stage exactly the subscription, certification, checker, roadmap, and retirement deletions, then run:

```bash
git commit -m "Adopt merged tracked hook standard pin"
```

Expected: the tracked hook runs the fast candidate lane and the commit succeeds without `--no-verify`.

### Task 2: Review and close out the completing artifacts

**Files:**
- Modify: `.agents/plans/2026-12-28-tracked-hook-pin-update.md`
- Modify: `.agents/specs/2026-12-28-tracked-hook-pin-update.md`

**Interfaces:**
- Consumes: Task 1's implementation commit and the repository review runbook.
- Produces: accurate completion state and publication evidence for handoff.

- [x] **Step 1: Inspect the complete diff and obtain independent review**

Inspect `git status`, `git diff --check`, and the full branch diff. Use the repository review route for a fresh review of the exact final diff, focused on pin coherence, artifact-retirement scope, stale links, and whether semantic claims exceed mechanical evidence.

- [x] **Step 2: Remediate findings and re-review when required**

Fix actionable findings within this slice's scope. Do not broaden into standard text, workflow behavior, or future portable-profile roadmap slices unless a finding shows this pin adoption is incorrect.

- [x] **Step 3: Mark completion truthfully and commit bookkeeping**

After implementation and review are complete, mark this plan and the specification `completed-awaiting-retirement`, keep both files tracked through the completing PR, and commit the bookkeeping through the tracked hook.

## Completion and publication boundary

Push `tracked-hook-pin-update`, open a Draft PR to `main`, verify the remote head SHA equals local HEAD, and require a full hosted validation run green on that exact head before merge consideration. Publication, Ready transition, and merge are handoff actions rather than unchecked implementation tasks in this plan.
