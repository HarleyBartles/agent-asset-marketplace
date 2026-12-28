# PR Instructions Runbook

## When

Use after implementation and review are complete and source needs publication.

## Required capabilities

- Publish completed source through the approved repository route.
- Use the repository worktree, source custody, validation, and publication procedures.
- Verify the completed tree and report evidence.
- Maintain plan and specification status through completion.

## Optional capabilities

None.

## Required repository-owned skills

None.

## Optional repository-owned skills

None.

## Composition

Before Ready, complete the repository's plan and specification closeout procedure: promote enduring content, mark governed artifacts `completed-awaiting-retirement`, retain them in the PR, and verify the published head contains them. Commit through the tracked hook, push the task branch, open a Draft PR, and verify the published head.

Draft is a commercial/review handoff posture, not a hosted-CI suppression mechanism in this public repository. Hosted validation starts when a Draft or Ready PR opens and when its code changes; marking Ready or converting back to Draft does not queue duplicate same-head validation. When the agent hands off a fully reviewable Draft, every agent-owned plan item is complete and human-owned Ready or merge actions must not remain unchecked. Keep the plan open only when the Draft is explicitly declared incomplete. Whoever later changes the PR state applies the repository's Ready preflight at that time.

## Doctrine and contracts

- [Repository command contract](../contracts/repo-standards-commands.json)
- [Completed artifacts](../doctrine/completed-artifacts.md)

## Local commands and paths

The base branch is `main`. Diff-dependent validation is oriented to `main`; a retarget away from `main` is outside the ordinary merge path and requires explicit human direction rather than treating the main-oriented hosted run as complete integration evidence. Hosted proof comes from a full `Marketplace validation` run that completed successfully on the exact pushed PR head SHA after the current base ref was established. Pending, missing, failed, stale-head, stale-base, and metadata-only skipped runs are not green even if GitHub aggregation presents the skipped jobs as successful. A code change invalidates prior validation; a base-changing edit invalidates earlier validation even when the head SHA is unchanged; a title/body-only edit does not. Ordinary merge requires exact-head and current-base full-run green evidence. Current base means the selected target branch, not a strict up-to-date requirement whenever `main` advances. A hosted-check exception requires explicit human authorization, exact PR/base/head/run evidence, fresh independent same-head review, local complete-gate evidence where technically possible, a residual-risk statement, and post-merge verification.

## Evidence contract

Return the verified PR URL, head SHA, validation boundary, and any blocker.

## Prohibited combinations

Do not publish directly to `main` without explicit authorization or bypass the pre-commit hook.

## Playbook routing

None.

## Unslop profile routing

Read the [repository Unslop profile](../unslop/repository.md) when preparing a pull request or reporting publication status. If `$unslop-profiles` is available, check material completion, validation, and GitHub-state claims against their owning evidence. Correct only unsupported or over-scoped claims.
