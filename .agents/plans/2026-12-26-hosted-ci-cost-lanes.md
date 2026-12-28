# Hosted CI Cost Lanes Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use subagent-driven-development or executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make this public repository's hosted validation run early without duplicate metadata runs, fix hosted validation of merge commits, and ship explicit public/private CI cost lanes in the tracked-hook standard.

**Architecture:** Use Survival Simulator's proven workflow-filter model: subscribe to the minimum pull-request events, filter base-changing edits in the job condition, and isolate metadata-only concurrency groups. Keep one candidate-preserving hosted gate, but correct its first-parent selection for merge commits. Ship two explicit workflow examples rather than inferring cost policy from repository visibility.

**Tech Stack:** GitHub Actions YAML, Bash tracked hooks, Python/pytest, PyYAML, the repository `tools/run.py` generation and validation bus.

**Execution Strategy:** `executing-plans` - recommended because the workflow, hook, shipped standard, tests, certification, and generated output are tightly coupled and the user directed this agent to perform the slice; confirm before execution.

**Status:** completed-awaiting-retirement

**Spec:** `.agents/specs/2026-12-26-hosted-ci-cost-lanes-design.md`

**Integration reconciliation:** After implementation, upstream PR #361 landed the fast-commit local-hook redesign. The merged end state preserves this plan's hosted cost-lane trigger and merge-evidence decisions while adopting the upstream explicit local-depth policy: the normal hook runs `commit-gate --check` locally and exact-head hosted validation runs `ci --check`. Earlier task text that expected one complete local hook lane is superseded by that integrated design; it does not reopen the completed cost-lane scope.

## Global Constraints

- Do not enable branch protection or a merge queue in this slice.
- Do not migrate Rooms Mostly, Survival Simulator, other consumers, or installed user plugin copies.
- Do not weaken the complete candidate-preserving gate or permit hook bypass.
- Draft suppression belongs only to the private/paid-minute lane.
- The public/free-minute lane must not subscribe to `ready_for_review` or `converted_to_draft`.
- Neither lane may subscribe to `converted_to_draft`.
- Metadata-only edits must skip before runner allocation and must not cancel active validation.
- Base retargets must run validation because they change integration context.
- A metadata-only skipped workflow is not validation evidence.
- Use LF line endings for written files.
- Source and adapter/overlay edits precede `py -3 tools/run.py marketplace --apply` regeneration.
- Do not run full `ci --check` immediately before a normal commit; commit through the tracked hook.

## Review Focus

- GitHub reports a skipped conditional job as successful even though it did not validate; reviewers must distinguish that metadata-only success from a full same-head validation run. Task 2 pins the skip behavior and guidance, but live GitHub aggregation cannot be fully simulated locally.
- The tests use a small local evaluator for the workflow expressions actually present. It proves payload-shape decisions, but it is not a complete GitHub Actions expression engine; review any future expression change before assuming the tests still model it.
- In the private lane, a pathological ready-to-draft-to-ready roundtrip can restart validation because static event data cannot prove equivalent validation is already running. Task 2 must document this edge rather than overclaiming perfect deduplication.
- Replacing the old generic workflow asset path can break a consumer that copies documentation mechanically from a newer package while still looking for the old filename. Task 2 must make the rename explicit in the standard, skill guide, and shipping tests.
- First-parent selection makes merge commits validatable; it does not prove the semantic correctness of a conflict resolution. Reviewers still inspect merge-resolution diffs and exact-head hosted evidence.

---

### Task 1: Fix hosted merge-commit parent selection in the repository hook and shipped starter

**Files:**
- Modify: `githooks/pre-commit`
- Modify: `skills/tracked-repo-hooks/assets/hooks/pre-commit`
- Test: `tests/repository/test_tracked_hook_candidate.py`
- Test: `skills/tracked-repo-hooks/tests/assets/test_pre_commit_starter.py`
- Retire: `.agents/plans/2026-12-26-resource-closeout-review-fixes.md`

**Interfaces:**
- Consumes: approved spec section `Hook merge-parent contract`.
- Produces: hosted mode resolves `VALIDATION_PARENT` to the requested commit's first parent when one exists and to empty for a root commit. No public interface is added; later tasks rely on the fixed hook text remaining synchronized in both hook copies.

- [x] **Step 1: Retire the eligible predecessor plan**

Remove `.agents/plans/2026-12-26-resource-closeout-review-fixes.md` in this first substantive commit. Its completed scope shipped through merged PR #359 and its durable content is in canonical skill/test/divergence surfaces already present in this successor base.

- [x] **Step 2: Add repository-hook failing tests for ordinary, merge, and root parent selection**

Extend the fixture script in `tests/repository/test_tracked_hook_candidate.py` so an optional `HOOK_GATE_HEADS` environment variable receives one `git rev-parse HEAD` line per gate execution. Add a real Git-history test that:

1. creates an ordinary child commit and records its first parent;
2. creates a side branch and a `--no-ff` merge commit whose first parent is known;
3. runs hosted mode on both commits from clean detached checkouts;
4. asserts the observed gate HEADs are exactly the ordinary parent and merge first parent;
5. asserts the hook does not emit `cannot set candidate validation parent`.

Add or adapt a root-commit hosted assertion proving the unborn path still executes the adapter rather than resolving a parent.

- [x] **Step 3: Add portable-starter failing tests for the same behavior**

In `skills/tracked-repo-hooks/tests/assets/test_pre_commit_starter.py`, add a merge-history hosted test whose adapter records `git rev-parse HEAD`; assert the recorded value equals `git rev-parse <merge>^1`. Add a root hosted assertion using an adapter that records whether `git rev-parse --verify HEAD` fails, expecting the unborn path. Ordinary parent coverage may be in the same merge-history test when it first validates an ordinary child commit.

- [x] **Step 4: Run the new tests and verify they fail for the current defect**

Run:

```bash
py -3 -m pytest tests/repository/test_tracked_hook_candidate.py skills/tracked-repo-hooks/tests/assets/test_pre_commit_starter.py -q
```

Expected: the merge-commit tests fail because hosted setup reports `cannot set candidate validation parent` or never reaches the adapter. Pre-existing non-merge tests may pass.

- [x] **Step 5: Implement first-parent resolution in both hook copies**

In `githooks/pre-commit` and `skills/tracked-repo-hooks/assets/hooks/pre-commit`, replace the `git rev-list --parents` plus whitespace-split logic with first-parent revision resolution equivalent to:

```bash
VALIDATION_PARENT=$(git rev-parse --verify "$REQUESTED_COMMIT^1" 2>/dev/null || true)
```

Keep the existing empty-parent unborn path unchanged. Keep all other candidate-preservation behavior unchanged.

- [x] **Step 6: Run the focused hook tests and verify they pass**

Run the same pytest command from Step 4. Expected: PASS. If Windows path or Git default-branch differences appear, make the test use explicit branch-independent parent SHAs rather than branch names.

- [x] **Step 7: Commit the hook fix and predecessor retirement**

```bash
git add githooks/pre-commit skills/tracked-repo-hooks/assets/hooks/pre-commit tests/repository/test_tracked_hook_candidate.py skills/tracked-repo-hooks/tests/assets/test_pre_commit_starter.py .agents/plans/2026-12-26-resource-closeout-review-fixes.md
git commit -m "Fix hosted validation of merge commits"
```

Expected: the tracked hook runs the complete candidate gate and the commit succeeds without `--no-verify`.

### Task 2: Implement explicit public/private hosted-CI cost lanes

**Files:**
- Modify: `.github/workflows/marketplace-validation.yml`
- Create: `tests/repository/test_hosted_validation_workflow_filter.py`
- Create: `skills/tracked-repo-hooks/tests/assets/workflow_expression.py`
- Modify: `skills/tracked-repo-hooks/tests/assets/test_hosted_workflow.py`
- Create: `skills/tracked-repo-hooks/assets/workflows/github-actions-hosted-gate-public-free.yml`
- Create: `skills/tracked-repo-hooks/assets/workflows/github-actions-hosted-gate-private-paid.yml`
- Delete: `skills/tracked-repo-hooks/assets/workflows/github-actions-hosted-gate.yml`
- Modify: `skills/tracked-repo-hooks/SKILL.md`
- Modify: `skills/tracked-repo-hooks/references/standard.md`
- Modify: `skills/tracked-repo-hooks/tests/evaluator-only/adoption-scenarios.md`
- Modify: `skills/tracked-repo-hooks/tests/assets/test_lane_policy_standard.py`
- Modify: `skills/repo-worker-base/references/repository-validation-contract.md`
- Modify: `skills/using-superpowers-plus/tests/pressure/ci-parity.md`
- Modify: `skills/using-superpowers-plus/tests/pressure/workflow-inventory.md`
- Modify: `.agents/contracts/standards-certification.md`
- Modify: `.agents/runbooks/pr.md`
- Create: `.agents/plans/README.md`
- Modify: `tests/shipping/test_aom_tracked_repo_hooks_assets.py`
- Regenerate: `dist/` through the canonical marketplace apply path

**Interfaces:**
- Consumes: Task 1's synchronized hook copies and approved spec sections `Hosted lane contract`, `Standards and asset design`, `Planning-home README`, and `Verification design`.
- Produces: `workflow_expression.py` test helpers `evaluate(expression, context)`, `interpolate(template, context)`, and `pull_request_context(action, *, draft=False, changes=None, event_name='pull_request', run_id=1001, number=42)`; two optional workflow asset paths; repository guidance that defines exact-head green evidence and the exceptional waiver.

- [x] **Step 1: Write failing repository workflow-filter tests**

Create `tests/repository/test_hosted_validation_workflow_filter.py`. Load the real `.github/workflows/marketplace-validation.yml` with `yaml.BaseLoader`, load `workflow_expression.py` by file path, and evaluate the real `jobs.marketplace-validation.if` expression and concurrency template against payload shapes. Assert:

- pull-request types are exactly `opened`, `reopened`, `synchronize`, `edited`;
- the displayed job context remains exactly `marketplace-validation`;
- draft and ready `opened`, `reopened`, and `synchronize` run;
- title-only, body-only, and combined title/body edits skip;
- base retargets run, including draft base retargets;
- `ready_for_review` and `converted_to_draft` are absent;
- metadata edits get a run-specific concurrency key unlike the ordinary validation key;
- base retargets share the ordinary validation key;
- `push` and `workflow_dispatch` contexts evaluate as running validation.

- [x] **Step 2: Write failing shipped-lane workflow tests**

Create `workflow_expression.py` with the three helper functions named in Interfaces. Implement only the expression forms used by these workflows: dotted `github` lookups with missing values as empty strings, single-quoted strings, booleans, parentheses, `==`, `!=`, `&&`, and `||`, plus GitHub-like loose equality where needed.

Extend `skills/tracked-repo-hooks/tests/assets/test_hosted_workflow.py` to parametrize the public and private workflow paths. Preserve the existing checkout/hosted-command execution assertions for each example. Add behavior assertions that:

- public types are `opened`, `reopened`, `synchronize`, `edited`;
- private types are those four plus `ready_for_review`;
- neither contains `converted_to_draft`;
- public draft code events run;
- private draft open/reopen/synchronize/base-retarget events skip;
- private non-draft open/reopen/synchronize events run;
- private non-draft `ready_for_review` runs and uses the ordinary validation concurrency key;
- title/body-only edits skip before runner allocation in both lanes;
- non-draft base retargets run in both lanes;
- metadata-only edits receive run-specific concurrency keys while base retargets use the ordinary validation key.

Update `tests/shipping/test_aom_tracked_repo_hooks_assets.py` so packaging expects both new workflow assets and no longer expects the deleted generic asset.

- [x] **Step 3: Run focused tests and verify the current workflow/assets fail**

Run:

```bash
py -3 -m pytest tests/repository/test_hosted_validation_workflow_filter.py skills/tracked-repo-hooks/tests/assets/test_hosted_workflow.py tests/shipping/test_aom_tracked_repo_hooks_assets.py -q
```

Expected: FAIL because the Marketplace workflow still has the draft guard and wrong triggers, the two lane assets do not exist, and shipping expectations still name the old asset.

- [x] **Step 4: Implement the Marketplace public-lane workflow**

Edit `.github/workflows/marketplace-validation.yml`:

- use pull-request types `opened`, `reopened`, `synchronize`, `edited`;
- remove `ready_for_review` and the `draft == false` job guard;
- keep the job name/context exactly `marketplace-validation`;
- make the job condition run non-pull-request events, non-`edited` pull-request events, and only base-changing `edited` events;
- use a concurrency expression of the form `marketplace-validation-<pr-number-or-ref>-<validation-or-run-id>` where metadata-only edits use `github.run_id` and all validation-relevant events use the ordinary validation key;
- leave checkout, exact commit validation, Python setup, dependency installation, and `githooks/pre-commit` invocation unchanged.

- [x] **Step 5: Implement the two shipped workflow examples**

Create `github-actions-hosted-gate-public-free.yml` and `github-actions-hosted-gate-private-paid.yml` from the existing optional hosted-gate structure. Both examples keep the same exact-commit checkout, intentionally failing prerequisite seam, clean-detached check, and `bash githooks/pre-commit --hosted "$COMMIT_SHA"` invocation. Use comments to name the cost lane and warn that copied workflows are repository-owned.

The public example uses the public trigger/job/concurrency contract. The private example adds `ready_for_review`, keeps draft events skipped, and otherwise uses the same metadata/base-retarget filtering and concurrency isolation. Delete `github-actions-hosted-gate.yml`.

- [x] **Step 6: Update skill, standard, adoption, certification, PR, and planning-home guidance**

Make these documentation changes together:

- `skills/tracked-repo-hooks/references/standard.md`: require adopters to choose and certify public/free-minute or private/paid-minute lane behavior; state draft, metadata, base-retarget, exact-head evidence, branch-protection-optionality, and waiver-ownership rules; replace the old workflow asset entry with the two new optional examples.
- `skills/tracked-repo-hooks/SKILL.md`: explain the two lanes and link both examples without making either mandatory.
- `skills/tracked-repo-hooks/tests/evaluator-only/adoption-scenarios.md`: update expected adoption decisions so evaluators must choose and justify a cost lane rather than copy a generic workflow.
- `.agents/contracts/standards-certification.md`: state that this public repository uses the public/free-minute lane, describe the exact-head full-run evidence rule, and keep the existing definition-pin language truthful without inventing a future pin.
- `.agents/runbooks/pr.md`: replace any implication that draft means no CI with the public-lane rule; state that ordinary merge requires a full hosted validation run green on the exact current head, metadata-only skipped runs are not green, and exceptions require explicit human authorization plus recorded evidence.
- `.agents/plans/README.md`: add a short pointer saying active in-flight plans live in this directory, normally as flat files with clearly named grouping permitted for larger slices, directing authors to the planning runbook/writing-plans guidance, and routing custody decisions to existing doctrine without duplicating it.

- [x] **Step 7: Run focused workflow, asset, hook, and shipping tests before regeneration**

Run:

```bash
py -3 -m pytest tests/repository/test_hosted_validation_workflow.py tests/repository/test_hosted_validation_workflow_filter.py tests/repository/test_tracked_hook_candidate.py skills/tracked-repo-hooks/tests/assets tests/shipping/test_aom_tracked_repo_hooks_assets.py -q
```

Expected: shipping packaging may still fail because `dist` is stale; workflow and behavior tests should pass. If the shipping byte-identity test fails only because generated output is stale, proceed to regeneration.

- [x] **Step 8: Regenerate generated marketplace output**

Run:

```bash
py -3 tools/run.py marketplace --apply
```

Expected: generated `dist` output reflects the renamed workflow assets and changed tracked-hook skill. Inspect `git status` and `git diff --stat` to confirm no unrelated generated churn is staged blindly.

- [x] **Step 9: Commit the cost-lane implementation**

Stage the intended source, test, guidance, deleted predecessor asset, and regenerated output, then run:

```bash
git commit -m "Implement hosted CI cost lanes"
```

Expected: the tracked hook runs the complete candidate gate and the commit succeeds without `--no-verify`.

## Completion and publication boundary

After both commits, run independent review according to the repository review runbook, resolve findings, update the plan checkboxes/status truthfully, push the branch, open the PR, and verify the exact remote head. Hosted validation must pass on the exact final head before merge consideration. Publication and merge are handoff evidence, not unchecked implementation tasks in this plan.
