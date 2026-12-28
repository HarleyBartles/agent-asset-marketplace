# Workflow inventory

Inventory refreshed after the hosted cost-lane slice made the public-repository lane explicit: Draft PRs validate, ready/draft transitions do not duplicate validation, metadata-only edits skip without cancelling validation, and base retargets validate the exact proposed commit.

| workflow/caller                                | event                                                           | branch/state                            | automatic? | validation-equivalent? | runs during Draft?              | rationale                                                                      |
| ---------------------------------------------- | --------------------------------------------------------------- | --------------------------------------- | ---------- | ---------------- | ------------------------------- | ------------------------------------------------------------------------------ |
| `.github/workflows/marketplace-validation.yml` | `pull_request`: opened, reopened, synchronize, edited | PR head SHA | yes        | yes              | yes                             | canonical hosted validation checks the exact proposed commit, including Draft PRs; metadata-only edits skip |
| `.github/workflows/marketplace-validation.yml` | `push`                                                          | `main` only                             | yes        | yes              | n/a                             | post-merge/main validation                                                     |
| `.github/workflows/marketplace-validation.yml` | `workflow_dispatch`                                             | manually selected ref                   | no         | yes              | only when explicitly dispatched | explicit manual operation, not Draft iteration                                 |

## Workflow definition facts

There is one tracked executable workflow YAML: `.github/workflows/marketplace-validation.yml`. It has no `workflow_call`, `workflow_run`, `pull_request_target`, or `schedule` trigger. It has one job, `marketplace-validation`, which checks out `github.event.pull_request.head.sha || github.sha`, asserts that exact commit is detached and clean, fetches `origin/main`, installs Python 3.12 dependencies, and invokes `githooks/pre-commit` with the same SHA as `REPO_STANDARDS_HOSTED_COMMIT`. Draft PR events receive the gate. `ready_for_review` and `converted_to_draft` are not subscribed. Title/body-only edits skip the job before runner allocation and use run-specific concurrency; base retargets run in the ordinary validation concurrency group.

## Caller search

The live-repository search covered `.github`, `tools`, `.agents`, `tests`, and the root package/config files for local reusable workflows, workflow events, Actions dispatch calls, and equivalent CI commands. Results are classified as follows:

| hit class                     | result                                                                                                     |
| ----------------------------- | ---------------------------------------------------------------------------------------------------------- |
| executable workflow caller    | none beyond the canonical workflow above                                                                   |
| manual-only caller            | `workflow_dispatch` in the canonical workflow                                                              |
| documentation or test fixture | references to the tracked hook and `tools/run ci --check` in runbooks, plans, specs, and pressure fixtures |
| irrelevant                    | historical/completed plan prose and generated/downstream copies                                            |

The canonical pull-request workflow automatically runs the equivalent gate during Draft PR iteration. Feature-branch pushes remain excluded, while a manual dispatch on a selected ref remains an explicit operator action.
