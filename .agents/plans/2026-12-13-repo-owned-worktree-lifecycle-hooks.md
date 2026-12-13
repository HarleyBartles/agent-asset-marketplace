# Repo-owned worktree lifecycle hooks

Status: implementation-complete-awaiting-review.

Goal: Let the generic worktree helper invoke optional repository-owned setup and teardown capabilities, so a repository can provision its local environment on creation and safely release it on removal without a repo-specific fork.

## Scope

- `skills/using-git-worktrees/scripts/new_worktree.py`: dispatch optional `worktree-setup --apply` after submodules and dependencies complete; preserve existing behavior when the repo does not advertise the capability; fail visibly and retain the newly created worktree if setup fails.
- `skills/finishing-a-development-branch/scripts/remove_worktree.py`: call optional `worktree-remove --check` during preview and recheck then call `worktree-remove --apply` only after dirty-worktree refusal checks pass and before filesystem removal; stop on a repo-owned refusal or failure.
- Both owning `SKILL.md` files: document capability names, arguments, ordering, absent-capability compatibility, and partial-failure behavior.
- `skills/using-git-worktrees/tests/scripts/test_worktree_scripts.py`: behavior tests using disposable repositories and repo command-bus fixtures.
- Regenerate the marketplace package and metadata from canonical skill sources.

## Execution

1. [x] Commit this plan before implementation.
2. [x] Add exact lifecycle dispatch semantics and behavior tests. Prove the new refusal and failure tests fail for the intended reason before restoring the implementation.
3. [x] Update both source skill instructions and add positive, negative, absent-hook, dirty-tree, ordering, and setup-failure coverage.
4. [x] Run focused script tests and `tools/run.py marketplace --apply`, then check generated artifacts and `git diff --check`.
5. [ ] Obtain independent review of the exact tree, including consumer safety, cleanup authority, failure handling, compatibility, and tests. Address findings and re-review.
6. [ ] Commit through the tracked hook and prepare a focused Draft PR into `main`; do not merge without fresh review and required checks.

## Safety contract

The generic helper never guesses or removes project resources itself. A repository capability owns project-specific cleanup and must bind it to the exact target path and verify ownership before destructive action. A missing capability is a no-op. A failed setup or cleanup stops the helper and leaves the worktree registered for recovery.
