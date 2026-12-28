# CI lane evidence

## Canonical CI registry

The hosted workflow `.github/workflows/marketplace-validation.yml` checks out and validates the exact proposed commit SHA for pull requests, or `github.sha` for pushes and manual runs:

```text
REPO_STANDARDS_HOSTED_COMMIT=<exact-proposed-commit-sha> githooks/pre-commit
```

The hook reads `.agents/contracts/repo-standards-commands.json`. Its `local-check` vector runs candidate-owned `tools/run.py commit-gate --check`; its `hosted-check` vector runs candidate-owned `tools/run.py ci --check`. The hook never runs an apply target. The complete `ci` lane currently expands through `python-runtime`, `normalize`, `lint`, `format`, `validate-fast`, `repo-standards-fast`, `inventory`, `marketplace`, `tests-fast`, `validate-skill-scripts`, `validate-tool-cli`, `tests-integration`, and `tests-shipping`.

## Local and hosted sequences

| path | sequence | evidence result |
| ---- | -------- | --------------- |
| hosted Draft or Ready PR, or `main` push | checkout and assert the exact PR head SHA or `github.sha` -> fetch `origin/main` -> tracked hook -> hosted-mode candidate materialization -> declared `ci --check` | exact-head complete hosted validation; a full green current-head run after the current base was established is ordinary merge evidence |
| normal local commit | tracked hook -> materialize the exact candidate -> local-mode declared `commit-gate --check` | exact-candidate fast-lane feedback; not hosted merge evidence |
| local uncommitted full check | `tools/run ci --check` when explicitly needed | same complete target lane as hosted validation, but local output is not hosted merge evidence |

The tracked pre-commit hook is the local candidate gate and hosted workflow entrypoint. Hosted CI passes the exact PR head SHA, or `github.sha` for other events, as `REPO_STANDARDS_HOSTED_COMMIT`; both the workflow and hook reject a mismatch between that SHA and detached `HEAD`. The hook materializes that commit or staged candidate in a disposable checkout, selects the lane declared by the candidate contract, and verifies validation did not change maintained candidate files or the candidate index.

## Anti-bypass proof

| workflow/caller | event | branch/state | automatic? | validation-equivalent? | runs during Draft? | rationale |
| --------------- | ----- | ------------ | ---------- | ---------------------- | ------------------ | --------- |
| `marketplace-validation.yml` PR job | opened/synchronize/reopened | any PR, exact PR head | yes | yes | yes | checks the proposed commit on every PR update |
| `marketplace-validation.yml` PR job | edited | base retarget | yes | yes | yes | changed integration context receives exact-head validation |
| `marketplace-validation.yml` PR job | edited | title/body-only metadata | yes | no | skipped job | skips before runner allocation and uses isolated concurrency |
| `marketplace-validation.yml` PR job | ready/draft transitions | `ready_for_review`/`converted_to_draft` | no subscription | no | no duplicate | transition events do not queue duplicate same-head validation |
| `marketplace-validation.yml` push | push | `main` | yes | yes | n/a | feature branches are excluded |
| `marketplace-validation.yml` manual | `workflow_dispatch` | selected ref | no | yes | only by explicit dispatch | separate manual operation, not an automatic bypass |

No other tracked executable workflow, workflow caller, dispatch script, or scheduled automation was found that invokes an equivalent validation path. Any future caller must be added to `workflow-inventory.md` and this table before it can be considered lane-safe.
