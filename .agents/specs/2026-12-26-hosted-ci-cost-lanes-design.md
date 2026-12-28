# Hosted CI cost lanes and merge-head validation

Status: completed-awaiting-retirement; approved by the user on 2026-12-26.

## Purpose

Hosted validation should start early where GitHub-hosted runner minutes are free, while private repositories retain deliberate cost control. For this public Marketplace repository, pull requests run hosted CI when opened, reopened, synchronized, or retargeted onto a different base. Draft status does not suppress that validation. Draft/ready transitions do not trigger or cancel duplicate validation, and title/body-only edits neither allocate a runner nor cancel active validation. Ordinary merge still requires a full hosted validation run green on the exact current PR head after the current base ref was established. This repository's diff-dependent validation remains oriented to `main`; retargeting away from `main` is outside the ordinary merge path rather than something the lane claims to validate as a fully base-aware integration.

The same slice fixes the demonstrated tracked-hook defect for hosted validation of merge commits: the hook must select the first parent rather than treating every parent token as one ref. It also updates the shipped tracked-hook standard and examples so adopters explicitly choose a public/free-minute lane or private/paid-minute lane instead of copying an implicit cost policy.

Branch protection is deliberately out of scope. The repository keeps the process-controlled gate model used by Survival Simulator: agents must verify the exact-head full green run before merge, with a narrow explicit exception path, rather than relying on GitHub status aggregation as the enforcement mechanism.

## Existing behavior and ownership

This repository is public. Its workflow `.github/workflows/marketplace-validation.yml` currently subscribes to `opened`, `synchronize`, `reopened`, and `ready_for_review`, and its job skips all draft pull requests. That behavior was based on the incorrect universal assumption that draft CI consumes scarce paid minutes. It delays hosted feedback on a public repository and creates a duplicate same-head run when a draft is marked ready.

The workflow does not subscribe to `edited`, so base retargets do not receive automatic hosted validation. It also has no metadata-aware concurrency isolation. Its single required job context is `marketplace-validation`.

Survival Simulator has the proven public-repository model: draft PRs run CI; `ready_for_review` and `converted_to_draft` are not subscribed; `edited` is subscribed only so base retargets run; title/body-only edits skip jobs before runner allocation while retaining static check contexts; metadata-only events use an isolated concurrency group so they cannot cancel active validation; base retargets share the validation concurrency group because the new base supersedes prior validation. Survival also documents that GitHub reports skipped conditional jobs as successful, so a skipped metadata-only run is not evidence of full validation.

The private-repository lane is different by design. Draft pull requests remain skipped to preserve paid minutes, while `ready_for_review` is the deliberate point at which validation spend starts. Non-draft open, reopen, synchronize, and base-retarget events validate. Title/body-only edits still skip before runner allocation and use metadata-isolated concurrency.

The tracked hook and shipped starter currently parse `git rev-list --parents -n 1` with two shell variables. On a merge commit, the second variable captures all remaining parent tokens as one invalid ref, causing hosted validation setup to fail before the gate. The correct validation parent is the first parent when one exists. For integration merge commits, the first parent is normally the already validated branch head; validating the merge candidate against that parent covers the merge resolution while preserving exact candidate-tree validation. Root commits have no validation parent and retain the existing unborn-head behavior.

Canonical ownership is split among this repository's workflow and hook, the `tracked-repo-hooks` skill and its optional assets, repository certification/runbook guidance, focused tests, and generated `dist` output. Other repositories and installed plugin copies are downstream consumers and are outside this slice.

## Hosted lane contract

The standard names two explicit lanes. An adopting repository chooses and certifies one; it does not infer cost behavior from repository visibility at runtime.

### Public/free-minute lane

Use this lane where standard GitHub-hosted pull-request runner usage is free for the repository. Its pull-request trigger types are `opened`, `reopened`, `synchronize`, and `edited`. It must not subscribe to `ready_for_review` or `converted_to_draft`.

The validation job runs for `opened`, `reopened`, and `synchronize` whether the pull request is draft or ready. It runs for `edited` only when the payload contains a base ref change. Title/body-only edits skip the job before runner allocation. Manual `workflow_dispatch` and protected-branch `push` behavior remain repository-specific but are not suppressed by draft metadata.

Concurrency uses the ordinary validation group for code and base-changing events. A metadata-only edit uses a run-specific group so it cannot cancel an active validation run. A base retarget uses the ordinary validation group because validation on the new base supersedes stale validation.

Draft-first publication is acceptable in this lane because hosted validation starts immediately. Marking ready does not start duplicate same-head validation. Converting back to draft is not a routine workflow step and also does not start or cancel validation.

### Private/paid-minute lane

Use this lane where hosted runner minutes are scarce or billed. Its pull-request trigger types are `opened`, `reopened`, `synchronize`, `edited`, and `ready_for_review`. It must not subscribe to `converted_to_draft`.

The validation job runs only for non-draft pull requests. Draft open, draft reopen, draft synchronize, and draft base-retarget events skip before runner allocation. For non-draft pull requests, `opened`, `reopened`, `synchronize`, and base-retarget `edited` events validate. `ready_for_review` validates because it is the deliberate transition from no-cost iteration to hosted-validation spend. Title/body-only edits skip before runner allocation and use isolated concurrency as in the public lane.

A pathological open-ready, convert-to-draft, convert-back-to-ready sequence can cause `ready_for_review` to restart validation while an earlier non-draft validation is still active. Static event data cannot determine whether equivalent validation is already running without a paid API probe. The lane keeps `ready_for_review` in the ordinary validation concurrency group so the events do not run parallel duplicates; the normal draft-first lifecycle does not encounter this edge.

### Exact-head green rule

A metadata-only skipped workflow is not validation evidence. Before ordinary merge, an agent must identify a full hosted validation run that completed successfully on the exact current PR head after the current base ref was established. Missing, pending, failed, stale-head, stale-base, or metadata-only skipped checks are not green. A code change invalidates the prior result; a base-changing edit invalidates earlier validation even when the head SHA is unchanged; a title/body-only edit does not.

Branch protection or rulesets remain an adopter-owned hardening choice. They are not required by the standard and are not enabled for this repository in this slice.

### Exceptional hosted-check waiver

Exceptions are narrow and explicit. They exist for external GitHub outage, workflow infrastructure failure unrelated to the candidate, or status aggregation that remains wrong after a full successful run on the unchanged exact head. They do not exist for convenience, schedule pressure, or a candidate-caused failure.

A waiver requires explicit human authorization in the current task, the exact PR/base/head and relevant run URLs, the completed full-run or infrastructure evidence, fresh independent review of the same head, local execution of the complete candidate gate where technically possible, the reason and residual risk, and post-merge verification. Any head or merge-candidate change invalidates the waiver. This repository's PR guidance records the rule concisely and links to the certification rather than inventing a parallel status system.

## Hook merge-parent contract

In hosted mode, resolve the validation parent with Git's first-parent revision syntax rather than whitespace-splitting every parent token. A merge commit uses its first parent. An ordinary commit uses its only parent. A root commit has no validation parent and uses the existing unborn-head path.

The exact candidate tree remains the committed pull-request head, not a synthesized merge or a working-tree approximation. The hook still requires a clean detached checkout whose HEAD equals the requested commit, materializes that commit's tree in the disposable candidate repository, loads configuration and adapters from the candidate, preserves author state, and does not repair or stage content.

The same fix applies to the repository hook and the shipped starter asset. Focused tests cover ordinary commits, merge commits, and root/unborn behavior. Tests must observe successful validation setup or the exact parent chosen rather than merely asserting source text.

## Standards and asset design

The `tracked-repo-hooks` standard requires exact-candidate protection and exact-head hosted full validation. After integration with the upstream fast-commit hook slice, local hook depth is an explicit certified repository policy rather than a universal complete-gate parity requirement. This slice adds cost-lane guidance without making free/paid hosted lane names imply local hook depth:

- adopters explicitly choose public/free-minute or private/paid-minute pull-request trigger behavior;
- draft suppression belongs only to the private/paid-minute lane;
- public/free-minute adopters do not subscribe to draft/ready transition events solely to rerun unchanged code;
- metadata-only edits must not allocate validation runners or cancel active validation;
- base retargets must validate because they change the integration context;
- required-check enforcement remains adopter-owned repository configuration;
- certification states the selected lane, exact-head evidence rule, and exception ownership.

Replace the single generic hosted-workflow asset with two clearly named examples, one for each lane, rather than making one workflow dynamically infer policy from repository visibility. Each example remains optional, copied and adapted by the consumer, and intentionally fails in its prerequisite step until adapted. The examples share the same candidate-preserving hook invocation and differ only where cost policy legitimately differs: trigger types, draft gating, metadata filtering, and explanatory comments.

Update the skill guidance, adoption scenarios, repository certification, PR runbook, and generated marketplace output together. Update pressure/inventory fixtures only where they encode the old draft-suppression posture. Do not migrate Rooms Mostly, Survival Simulator, or other consumers in this slice; they consume immutable or explicitly refreshed standard versions through their own repositories.

## Planning-home README

Add `.agents/plans/README.md` as a small point-of-use pointer because the repository has adopted `.agents/plans/` but previously lacked local orientation there. It states that active in-flight plans live in that directory, normally as flat files with clearly named grouping permitted for larger slices, directs authors to the planning runbook and writing-plans guidance, and points artifact custody questions to the existing doctrine. It does not duplicate detailed custody policy, create a second status system, or copy Survival Simulator's repository-specific roadmap text.

## Verification design

Adapt Survival Simulator's workflow-filter test approach rather than relying only on static YAML wording. The Marketplace test exercises the real workflow's pull-request trigger inventory, job condition, and concurrency expression against payload shapes for:

- draft and ready open/reopen/synchronize events;
- title-only, body-only, and combined title/body edits;
- base retargets, including draft base retargets in the public lane;
- absence of `ready_for_review` and `converted_to_draft` subscriptions;
- metadata-only edits receiving an isolated concurrency key;
- base retargets sharing the ordinary validation concurrency key;
- non-pull-request events retaining the static job identity and running validation.

The shipped public and private workflow examples receive behavior-focused asset tests for their distinct lane decisions. Asset tests must not become exact-text mirrors; they should parse enough of the real YAML to prove draft, edit, retarget, transition, and concurrency behavior.

Hook tests create real Git histories. They prove a merge commit no longer fails validation-parent setup and selects its first parent, an ordinary commit still selects its only parent, and a root commit follows the unborn path. Both the repository hook integration tests and portable starter-asset tests cover the fixed behavior where practical.

Before implementation, write or update failing tests that expose the current workflow and hook defects. After source edits, run the focused tests, regenerate generated marketplace output through the canonical apply path, and let the tracked hook execute its certified candidate lane. Run the complete `ci --check` lane when full local evidence is needed; hosted CI remains the exact-head full validation gate on the PR head.

## Source and implementation scope

Expected source surfaces include:

- `.github/workflows/marketplace-validation.yml`;
- `githooks/pre-commit`;
- focused repository workflow and hook tests;
- `skills/tracked-repo-hooks/SKILL.md`, `references/standard.md`, hook/workflow assets, adoption scenarios, and asset tests;
- `.agents/contracts/standards-certification.md` and `.agents/runbooks/pr.md`;
- `.agents/plans/README.md`;
- workflow pressure/inventory fixtures or tests only where they encode obsolete policy;
- generated `dist` output through the canonical regeneration path.

Implementation should use two substantive commits after the approved specification and plan are committed:

1. the hook merge-parent fix, with red-first tests in the repository hook and shipped starter asset;
2. the cost-lane workflow, standard, examples, guidance, certification, README pointer, fixtures, and regenerated output.

## Exclusions and handoff

This change does not enable branch protection or a merge queue, migrate consumer repositories, alter installed user plugin copies, weaken exact-head hosted full-gate merge evidence, make validation optional, or add automatic hook repair. It does not attempt dynamic repository-visibility detection or API-based suppression of duplicate ready events.

After human approval of this specification, the implementation plan resolves exact file-by-file tasks, test ownership, expression-test structure, asset naming, and publication sequence against live source. The completing slice promotes durable rules into the canonical standard and repository guidance and follows repository planning-artifact custody.
