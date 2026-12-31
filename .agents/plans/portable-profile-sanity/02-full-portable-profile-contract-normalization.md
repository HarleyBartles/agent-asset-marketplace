# Portable Profile Contract Normalization Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use subagent-driven-development or executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Normalize portable subagent profile input, report, workflow-override, terminal, loop-breaker, packaging, and repo-local alignment contracts without changing model pins or extending automatic timeboxing.

**Architecture:** Keep every installed profile self-contained while making the maintainer-facing contract reference and semantic instruction tests the control surface. Normalize focused reviewers first, reconcile the already-timeboxed core reviewers and orchestration guidance second, normalize implementers third, then align the repo-local marketplace lens and profile installation/packaging surfaces. Complete all canonical source edits before one Marketplace regeneration and one coupled source-plus-generated implementation commit.

**Tech Stack:** Markdown subagent profiles, Python installer scripts, pytest semantic instruction tests, repository validation, and deterministic Marketplace generation.

**Execution Strategy:** `executing-plans` - human-selected native lane because the contract wording is tightly coupled across profiles, orchestration guidance, tests, packaging docs, and generated output; fresh task contexts would pay a high reconstruction cost for little isolation benefit. A whole-branch independent review remains required before publication.

**Status:** completed-awaiting-retirement

**Spec:** `.agents/specs/2026-12-26-portable-profile-sanity-design.md`

## Global Constraints

- Do not change profile model pins unless independently justified and separately approved.
- Do not give specialist lenses, `reviewer-fast`, or `reviewer-fixes` automatic wall-clock budgets in this slice.
- Do not remove existing tool-call loop breakers.
- Do not build shared profile generation machinery in this slice.
- Installed profile bodies must remain self-contained; `references/portable-profile-contract.md` is maintainer/orchestrator guidance, not a runtime include.
- A workflow may override report destination, report shape, delivery mechanism, or terminal-status vocabulary for delivery mechanics, but coverage truth is not overridable. A workflow may explicitly replace file-report delivery; when it does, the absence of `<log_path>` is not by itself a missing input.
- A complete review must never use partial terminal forms; a partial, budget-limited, input-limited, or otherwise incomplete review must never use complete terminal forms.
- Preserve role-specific inputs and checklists. Normalization means consistent semantics and labels, not identical input sets for every role.
- Edit canonical source under `skills/`; regenerate `dist/plugins/` only through `py -3.12 tools/run.py marketplace --apply`.
- Do not commit source-only intermediate states that make generated Marketplace output stale. Complete all canonical source edits first, regenerate once, and commit the coupled source-plus-generated result through the tracked hook.
- Do not measure latency/partial rates or decide role-scaled timeboxes here; those belong to Slice 3.
- Continuation inputs remain limited in Slice 2 to the core reviewer profiles that already implement them (`reviewer` and `reviewer-strong`). Do not add `<prior_review_report_path>` or `<continuation_scope>` to focused lenses, `reviewer-fast`, or `reviewer-fixes`; a partial result from those profiles is incomplete assigned-scope evidence, not authorization to invent unsupported continuation inputs.

## Review Focus

- `reviewer-fast: clean` means clean within its assigned cheap mechanical preflight scope, never whole-branch coverage.
- `reviewer-plans` has an isolation mode where `<diff_path>` is legitimately absent; input normalization must not make that mode invalid.
- Missing required review inputs must produce `blocked` evidence where a report destination exists, not a clean or partial-looking complete verdict.
- Workflow-supplied report or status contracts must not erase partial or blocked coverage.
- Focused-lens partial results do not support invented continuation inputs in Slice 2; only the core reviewer profiles that declare continuation inputs use that mechanism.
- The portable installer must never install repo-local `reviewer-marketplace.md`, users need an explicit restart warning after installed profiles change, and `.agents/agents/` repo-local profiles, user-global portable profiles, `.devin/agents/` overrides, and third-party vendor `assets/profiles/` are distinct custody lanes.

## Successor-slice ingress record

The first commit for this slice also retires `.agents/plans/2026-12-28-tracked-hook-pin-update.md` and `.agents/specs/2026-12-28-tracked-hook-pin-update.md`. Their full scope is present in current `main`: the subscription, checker, and certification all pin `d3bcfff295747cc4187fa145f70e0b1ac7c79b26`; their durable rules live in the tracked-hook standard, certification, workflow, tests, and runbooks. Do not restore those files.

---

### Task 1: Normalize focused reviewer profile contracts

**Files:**
- Modify: `skills/selecting-a-subagent/assets/reviewer-fast.md`
- Modify: `skills/selecting-a-subagent/assets/reviewer-fixes.md`
- Modify: `skills/selecting-a-subagent/assets/reviewer-plans.md`
- Modify: `skills/selecting-a-subagent/assets/reviewer-scripts.md`
- Modify: `skills/selecting-a-subagent/assets/reviewer-security.md`
- Modify: `skills/selecting-a-subagent/assets/reviewer-simplicity.md`
- Modify: `skills/selecting-a-subagent/assets/reviewer-skills.md`
- Modify: `skills/selecting-a-subagent/references/portable-profile-contract.md`
- Test: `skills/selecting-a-subagent/tests/behavior/test_focused_reviewer_contract_normalization.py`

**Interfaces:**
- Consumes: the approved design's terminal grammar, workflow-override boundary, loop-breaker preservation, and no-automatic-timebox constraint.
- Produces: a shared focused-reviewer contract used by Tasks 2 and 4; no runtime API is added.

- [x] **Step 1: Write the failing semantic contract tests**

Create `test_focused_reviewer_contract_normalization.py` using the existing `_norm()` / `_require()` style from `test_timeboxed_review_contract.py`. Cover at least these behaviors:

```python
FOCUSED = (
    "reviewer-fast",
    "reviewer-fixes",
    "reviewer-plans",
    "reviewer-scripts",
    "reviewer-security",
    "reviewer-simplicity",
    "reviewer-skills",
)

def test_focused_reviewers_share_terminal_grammar():
    for name in FOCUSED:
        text = _norm(ASSETS / f"{name}.md")
        _require(
            text,
            f"{name}: clean",
            f"{name}: n issue(s)",
            f"{name}: partial - clean",
            f"{name}: partial - n issue(s)",
            f"{name}: blocked",
            "complete review must never use the partial forms",
            "incomplete review must never use the complete forms",
        )


def test_focused_reviewers_have_no_automatic_wall_clock_budget():
    for name in FOCUSED:
        text = _norm(ASSETS / f"{name}.md")
        assert "<time_budget_minutes>" not in text


def test_focused_reviewers_normalize_report_and_workflow_override_contract():
    for name in FOCUSED:
        text = _norm(ASSETS / f"{name}.md")
        _require(
            text,
            "required unless the dispatching workflow explicitly supplies",
            "workflow-owned report destination",
            "coverage truth",
            "not overridable",
            "write tool",
            "plain utf-8",
        )
```

Add tests that pin these additional clauses:

- Every focused reviewer states that `<pr_description>` is optional.
- `<scan_findings>` remains optional where a role declares it; `<fix_diff_path>` is mode-required where a role declares scoped fix re-review; do not add either input to roles that do not consume it.
- `reviewer-plans` explicitly keeps `<diff_path>` optional for its plan/spec isolation mode while making clear when a branch-diff review requires it.
- `reviewer-fixes` distinguishes inputs required only for fix re-review or lens-aware re-review from inputs for a general small review, rather than making every mode-specific input universally required.
- Missing or unreadable required input produces a minimal `BLOCKED: <specific reason>` report when a report destination exists, with `## Coverage`, `coverage state: blocked`, nothing reviewed, and checks omitted because the package or input was unavailable.
- Every partial or blocked focused-reviewer report includes a `## Coverage` section naming coverage state, assigned scope, reviewed files or diff sections, unreviewed files or diff sections, checks completed, checks omitted or not reached, the reason coverage is incomplete, and recommended follow-up scope. Because these profiles do not declare continuation inputs in Slice 2, use `recommended follow-up scope`, not a promise that the same profile accepts a continuation pass. Complete unbudgeted reports do not require this section unless the workflow asks for it.
- If file or other durable report delivery is required and no report destination exists, the reviewer does not invent one and finishes `blocked` under the applicable terminal contract. An explicit workflow contract that replaces file-report delivery governs instead.
- `reviewer-fast` keeps a 25-call backstop; the other focused reviewers keep a 50-call backstop, and the wording distinguishes evidence-saturation stop rules from the hard backstop rather than contradicting itself about whether calls are counted.
- Loop-breaker or interrupted coverage uses a partial terminal form, while clean means complete coverage of the assigned lens scope only.
- `reviewer-fast` explicitly says its clean verdict is limited to cheap mechanical preflight coverage and is not whole-branch evidence.
- Focused reviewers do not declare `<prior_review_report_path>` or `<continuation_scope>` in Slice 2; partial focused-lens evidence is truthful incomplete assigned-scope evidence rather than authorization for unsupported continuation inputs.

- [x] **Step 2: Run the new tests and witness failure**

Run:

```bash
py -3.12 -m pytest skills/selecting-a-subagent/tests/behavior/test_focused_reviewer_contract_normalization.py -q
```

Expected: fail because most focused reviewers lack partial terminal forms, workflow-override coverage-truth language, optional `<pr_description>` labeling, and blocked-report coverage behavior.

- [x] **Step 3: Update the maintainer contract reference**

Update `skills/selecting-a-subagent/references/portable-profile-contract.md` so the Slice status and applicability matrix distinguish implemented Slice 2 behavior from remaining Slice 3 measurement work. Add concise maintainer-facing rules for:

1. Role-specific inputs remain role-specific; required/optional labels must be explicit.
2. `<log_path>` means the workflow-owned report destination when a workflow supplies that destination under another label; an explicit workflow contract may instead replace file-report delivery.
3. Inputs required for the selected review mode and delivery contract produce `blocked` when missing, not clean.
4. Partial terminal forms apply to incomplete assigned-scope coverage even when a profile has no wall-clock budget.
5. Partial or blocked focused-reviewer reports carry `## Coverage` with assigned/reviewed/unreviewed scope, omitted checks, incomplete-coverage reason, and recommended follow-up scope; unbudgeted profiles do not invent budget fields or unsupported continuation inputs.
6. `clean` for a focused lens means complete coverage of that assigned lens scope only.
7. Workflow overrides control delivery mechanics only; they cannot erase coverage truth.
8. The profile reference is not a runtime dependency.

Do not generate or include this reference from the profiles; repeat the needed meaning in each self-contained profile. Because no implementation state is committed before Task 6, the matrix may be written end-state-first only if Tasks 2 and 3 make the core reviewer and implementer rows true before that commit; do not treat the reference itself as evidence that those tasks are complete.

- [x] **Step 4: Normalize the seven focused reviewer profiles**

Edit only the contract sections of the seven profile files. Preserve frontmatter, model pins, lens checklists, advisory posture, role-specific inputs, and applicability cues. Normalize these sections consistently:

- Inputs and required/optional labels.
- Missing-input and blocked-report behavior.
- Partial/blocked `## Coverage` disclosure for unbudgeted assigned scopes.
- Report-write mechanics (`write` tool, plain UTF-8, no shell/PowerShell redirection).
- Workflow-override and coverage-truth boundary.
- Stop condition and loop breaker.
- Final response terminal grammar.

Keep `reviewer-plans` isolation mode valid without `<diff_path>`. Keep `reviewer-fixes` fix and lens-aware re-review scopes narrow. Where a focused profile says "do not count tool calls" while also imposing a hard tool-call backstop, reconcile that wording so the primary stop rule is evidence saturation while the backstop remains a hard stop. Keep `reviewer-fast` a one-shot cheap preflight and do not turn it into a deep reviewer. Update its status-line consistency wording only as needed so normalized partial terminal forms are recognized without weakening its cheap mechanical scope; where workflow-native terminal vocabulary would otherwise be invisible to that mechanical check, an optional `<terminal_status_contract>` input may carry the supplying workflow's vocabulary.

- [x] **Step 5: Run focused tests green**

Run:

```bash
py -3.12 -m pytest skills/selecting-a-subagent/tests/behavior/test_focused_reviewer_contract_normalization.py skills/selecting-a-subagent/tests/behavior/test_timeboxed_review_contract.py -q
```

Expected: pass. The existing timeboxed tests must remain green because this task does not add automatic budgets.

- [x] **Step 6: Do not commit yet**

Run:

```bash
git status --short
```

Expected: the focused reviewer source, contract reference, and test changes are present but uncommitted. Generated Marketplace output is intentionally stale at this boundary; committing now would fail the hook's freshness check. Continue to Task 2.

### Task 2: Reconcile core reviewers and selector guidance with the normalized contract

**Files:**
- Modify: `skills/selecting-a-subagent/assets/reviewer.md`
- Modify: `skills/selecting-a-subagent/assets/reviewer-strong.md`
- Modify: `skills/selecting-a-subagent/references/portable-profile-contract.md`
- Modify: `skills/selecting-a-subagent/SKILL.md`
- Modify: `skills/requesting-code-review/SKILL.md`
- Test: `skills/selecting-a-subagent/tests/behavior/test_core_reviewer_contract_normalization.py`
- Test: `skills/requesting-code-review/tests/behavior/test_focused_partial_interpretation.py`
- Modify: `skills/selecting-a-subagent/tests/behavior/test_timeboxed_review_contract.py`

**Interfaces:**
- Consumes: Task 1's shared focused-reviewer contract.
- Produces: one consistent reviewer contract across focused, general, and whole-branch reviewer seats while preserving Slice 1 timeboxing.

- [x] **Step 1: Write failing core-contract tests**

Create `test_core_reviewer_contract_normalization.py` with assertions that:

```python
def test_general_reviewer_uses_literal_reviewer_terminal_names():
    text = _norm(ASSETS / "reviewer.md")
    for form in (
        "reviewer: clean",
        "reviewer: n issue(s)",
        "reviewer: partial - clean",
        "reviewer: partial - n issue(s)",
        "reviewer: blocked",
    ):
        assert form in text
    assert "reviewer-reviewer" not in text


def test_core_reviewers_accept_workflow_report_destinations_without_losing_coverage_truth():
    for filename in ("reviewer.md", "reviewer-strong.md"):
        text = _norm(ASSETS / filename)
        _require(
            text,
            "workflow-owned report destination",
            "coverage truth",
            "not overridable",
            "take precedence",
        )
```

Also assert that both core reviewers preserve `<time_budget_minutes>`, `<prior_review_report_path>`, `<continuation_scope>`, the 10-minute automatic whole-branch default, the distinction between automatic whole-branch budgeting and non-automatic fix/focused budgeting, and the one-continuation cap.

Create `skills/requesting-code-review/tests/behavior/test_focused_partial_interpretation.py` asserting that the branch/PR review orchestration guidance:

```python
def test_focused_partial_is_not_treated_as_complete_or_continuable_by_default():
    text = _norm(SKILL)
    _require(
        text,
        "partial",
        "assigned scope",
        "not complete",
        "continuation inputs",
        "reviewer-strong",
        "do not invent",
        "unsupported continuation",
    )
```

The exact prose may differ, but the test must pin these semantic requirements: partial means incomplete coverage of the assigned scope; the prior-report/continuation-scope mechanism applies only to profiles whose input contract supports it (`reviewer` and `reviewer-strong` in this slice); and the orchestrator must not invent those inputs for focused lenses, `reviewer-fast`, or `reviewer-fixes`. It may re-dispatch only under the owning workflow's normal rules, accept documented residual coverage risk, or escalate.

- [x] **Step 2: Run the tests and witness failure**

Run:

```bash
py -3.12 -m pytest skills/selecting-a-subagent/tests/behavior/test_core_reviewer_contract_normalization.py skills/requesting-code-review/tests/behavior/test_focused_partial_interpretation.py -q
```

Expected: fail at least because `reviewer-strong` does not yet state the workflow-owned report-destination input semantics consistently and the branch/PR review guidance does not distinguish supported continuation inputs from focused-lens partial evidence.

- [x] **Step 3: Reconcile the two core profiles**

Make the minimum contract edits needed in `reviewer.md` and `reviewer-strong.md`:

- State that `<log_path>` is required unless the dispatching workflow explicitly supplies a workflow-owned report destination or explicitly replaces file-report delivery with another report-delivery contract.
- Use the same missing-input blocked-report semantics as Task 1.
- Keep Slice 1 clock, coverage, continuation, and terminal behavior intact.
- Remove or reconcile any wording that implies the strict default report path is unavoidable when an explicit workflow contract supplies another delivery route.
- Reconcile any "do not count tool calls" wording with the preserved hard 50-call backstop so evidence saturation is the primary stop rule and the backstop remains a hard stop.
- Do not change model pins or expand automatic timeboxing.

- [x] **Step 4: Update selector and contract-reference status**

Update `skills/selecting-a-subagent/SKILL.md`, `skills/requesting-code-review/SKILL.md`, and `references/portable-profile-contract.md` so orchestration guidance says:

- Partial terminal forms are part of the general portable reviewer contract, not only Slice 1 budgeted whole-branch reviews.
- Focused lens clean verdicts are scoped to the lens assignment and are not whole-branch evidence.
- A focused-lens partial result is incomplete assigned-scope evidence; do not invent unsupported continuation inputs for profiles that do not declare them.
- The prior-report/continuation-scope mechanism remains limited in this slice to `reviewer` and `reviewer-strong`.
- Automatic wall-clock budgeting remains limited to `reviewer-strong` whole-branch review and `reviewer` with `review_scope=whole-branch`.
- Measurement in Slice 3, not Slice 2, decides any role-scaled timeboxes or generation machinery.

- [x] **Step 5: Run selecting and requesting behavior tests green**

Run:

```bash
py -3.12 -m pytest skills/selecting-a-subagent/tests/behavior skills/requesting-code-review/tests/behavior -q
```

Expected: pass.

- [x] **Step 6: Do not commit yet**

Run:

```bash
git status --short
```

Expected: the core reviewer, selector, requesting-code-review, contract-reference, and test changes are present but uncommitted alongside Task 1's changes. Generated Marketplace output remains intentionally stale. Continue to Task 3.

### Task 3: Normalize implementer profile contracts

**Files:**
- Modify: `skills/selecting-a-subagent/assets/implementer.md`
- Modify: `skills/selecting-a-subagent/assets/implementer-strong.md`
- Modify: `skills/selecting-a-subagent/references/portable-profile-contract.md`
- Test: `skills/selecting-a-subagent/tests/behavior/test_implementer_contract_normalization.py`

**Interfaces:**
- Consumes: Tasks 1-2's workflow-override and report-delivery semantics.
- Produces: consistent implementer input/report/terminal/stagnation behavior; no reviewer coverage grammar is imposed on implementers.

- [x] **Step 1: Write failing implementer contract tests**

Create `test_implementer_contract_normalization.py` with assertions that both implementer profiles:

```python
def test_implementers_use_done_or_blocked_not_partial():
    for name in ("implementer", "implementer-strong"):
        text = _norm(ASSETS / f"{name}.md")
        _require(text, f"{name}: done", f"{name}: blocked")
        assert f"{name}: partial" not in text


def test_implementers_preserve_validation_truth_under_workflow_override():
    for name in ("implementer", "implementer-strong"):
        text = _norm(ASSETS / f"{name}.md")
        _require(
            text,
            "workflow-owned report",
            "validation",
            "tdd evidence",
            "not overridable",
        )
```

Also assert that both profiles make the implementation input classes explicit without inventing rigid placeholders existing workflows do not supply: task scope is required; relevant file paths, validation commands, and plan or review context must be supplied when needed for safe completion; missing inputs that prevent safe completion are a blocked condition. Assert that both profiles define a stagnation stop: repeated equivalent failed validation without a new hypothesis, missing required inputs, or a task requiring out-of-scope mutation stops with `blocked` and a report explaining completed work, remaining work, and validation state.

- [x] **Step 2: Run the tests and witness failure**

Run:

```bash
py -3.12 -m pytest skills/selecting-a-subagent/tests/behavior/test_implementer_contract_normalization.py -q
```

Expected: fail because the implementer profiles do not yet state a normalized stagnation/loop-breaker contract, explicit validation-truth override boundary, or explicit implementation input semantics.

- [x] **Step 3: Normalize implementer wording**

Make the minimum edits to both implementer profiles:

- Keep `<log_path>` required unless the workflow supplies an owned report destination or explicitly replaces file-report delivery with another report-delivery contract.
- Keep the implementation inputs role-generic rather than inventing rigid placeholder names the existing workflows do not supply: task scope is required, and relevant file paths, validation commands, and plan or review context must be included when needed for safe completion.
- Keep `done` and `blocked` as the only default terminal forms; do not introduce implementer partial statuses.
- State that workflow-supplied report shapes or status vocabulary control delivery mechanics only and cannot omit validation/TDD truth.
- Add a concise stagnation stop that does not impose a tool-call count: stop and report `blocked` when repeated equivalent validation failures produce no new hypothesis, required inputs are missing, or completion would require mutation outside the assigned scope.
- Preserve TDD instructions and evidence format.

Update the contract reference's implementer row and input/report conventions to match.

- [x] **Step 4: Run implementer and full profile behavior tests green**

Run:

```bash
py -3.12 -m pytest skills/selecting-a-subagent/tests/behavior -q
```

Expected: pass.

- [x] **Step 5: Do not commit yet**

Run:

```bash
git status --short
```

Expected: the implementer profile, contract-reference, and test changes are present but uncommitted alongside the earlier reviewer and orchestration changes. Generated Marketplace output remains intentionally stale. Continue to Task 4.

### Task 4: Align the repo-local marketplace reviewer

**Files:**
- Modify: `.agents/agents/reviewer-marketplace.md`
- Test: `tests/repository/test_reviewer_marketplace_profile.py`

**Interfaces:**
- Consumes: Tasks 1-2's normalized reviewer contract.
- Produces: repo-local lens alignment without making the lens portable or shipped by the portable installer.

- [x] **Step 1: Write the failing repo-local profile test**

Create `tests/repository/test_reviewer_marketplace_profile.py`. Assert that `.agents/agents/reviewer-marketplace.md`:

- keeps its marketplace checklist and `dist/**` applicability cues;
- uses the normalized reviewer terminal grammar `reviewer-marketplace: clean`, `reviewer-marketplace: N issue(s)`, `reviewer-marketplace: partial - clean`, `reviewer-marketplace: partial - N issue(s)`, and `reviewer-marketplace: blocked`;
- labels `<pr_description>` and `<scan_findings>` optional and labels `<fix_diff_path>` mode-required;
- states the workflow-owned report destination or explicit replacement delivery contract and the coverage-truth override boundary;
- requires the same unbudgeted partial/blocked `## Coverage` disclosure as the portable focused reviewers;
- has no `<time_budget_minutes>` automatic budget and does not declare `<prior_review_report_path>` or `<continuation_scope>`;
- is not present in `skills/selecting-a-subagent/assets/` and is excluded by the portable installer source inventory.

- [x] **Step 2: Run the test and witness failure**

Run:

```bash
py -3.12 -m pytest tests/repository/test_reviewer_marketplace_profile.py -q
```

Expected: fail because the repo-local lens still has only strict complete terminal forms and older report/input wording.

- [x] **Step 3: Align the marketplace lens**

Edit `.agents/agents/reviewer-marketplace.md` contract sections only. Preserve the marketplace-specific checklist and scope. Apply the same missing-input, workflow-override, loop-breaker, partial terminal, blocked terminal, report-write, and scoped-clean semantics as the portable focused reviewers. Do not add wall-clock budgeting.

- [x] **Step 4: Run the repo-local test and fast repository lane green**

Run:

```bash
py -3.12 -m pytest tests/repository/test_reviewer_marketplace_profile.py -q
py -3.12 tools/run.py tests-fast --check
```

Expected: the new test passes and the fast lane remains green.

- [x] **Step 5: Do not commit yet**

Run:

```bash
git status --short
```

Expected: the repo-local marketplace profile and repository test changes are present but uncommitted alongside the canonical source changes. Do not stage the changed repo-local profile into the main checkout for dogfooding; reviewers can evaluate the changed profile as source text, and the pre-existing runtime marketplace lens remains sufficient for marketplace-output review because its checklist is unchanged. Continue to Task 5.

### Task 5: Harden portable profile installation and packaging guidance

**Files:**
- Modify: `skills/selecting-a-subagent/scripts/install_profiles.py`
- Modify: `skills/selecting-a-subagent/SKILL.md`
- Modify: `skills/selecting-a-subagent/references/devin-desktop-profile.md`
- Modify: `skills/selecting-a-subagent/references/vendor-profile-packaging.md`
- Test: `skills/selecting-a-subagent/tests/scripts/test_install_profiles.py`
- Test: `skills/selecting-a-subagent/tests/behavior/test_profile_packaging_contract.py`

**Interfaces:**
- Consumes: the existing installer CLI (`--check` default, `--apply`, `--source`, `--target`, `--diff`) and the observed user-global drift failure mode.
- Produces: tested installer behavior and documentation that distinguishes portable user-global, repo-local, override, and third-party vendor profile lanes.

- [x] **Step 1: Write failing installer script tests**

Create `test_install_profiles.py` using `tmp_path` and `subprocess.run` with `sys.executable`. Define `run_installer(*args)` to invoke `Path(__file__).resolve().parents[2] / "scripts" / "install_profiles.py"` with `capture_output=True` and `text=True`, so canonical and generated copies each test their own script, and build each fixture `source` directory explicitly. Include at least one shipped-looking profile such as `implementer.md` and a decoy `reviewer-marketplace.md` in that fixture so the exclusion test is not vacuous. Test at least:

```python
def test_check_reports_missing_profiles_without_creating_target(tmp_path):
    result = run_installer("--check", "--source", source, "--target", target)
    assert result.returncode == 1
    assert "would be added or updated" in result.stdout
    assert not target.exists()


def test_apply_installs_shipped_profiles_preserves_unrelated_and_warns_restart(tmp_path):
    unrelated = target / "local-custom.md"
    result = run_installer("--apply", "--source", source, "--target", target)
    assert result.returncode == 0
    assert "restart" in (result.stdout + result.stderr).lower()
    assert unrelated.read_bytes() == original_bytes
    assert not (target / "reviewer-marketplace.md").exists()


def test_second_check_is_clean_after_apply(tmp_path):
    first = run_installer("--apply", "--source", source, "--target", target)
    second = run_installer("--check", "--source", source, "--target", target)
    assert first.returncode == 0
    assert second.returncode == 0
    assert "already installed" in second.stdout
```

Create the target directory and unrelated file before the preservation test so the test proves pre-existing user files survive. Add a drift case proving `--apply` updates an existing shipped profile, a no-flag case proving preview is the default, and a mode-conflict case proving `--check --apply` fails before mutation.

- [x] **Step 2: Write failing packaging guidance tests**

Create `test_profile_packaging_contract.py` asserting that the selector and packaging references collectively state:

1. first-party portable profiles are canonical under `skills/selecting-a-subagent/assets/` and copied into generated plugin output;
2. `install_profiles.py --apply` installs those portable profiles to the user-global Devin agents directory;
3. an IDE restart is required before changed installed profiles are reliably picked up;
4. `.devin/agents/` is user-managed override custody and is not created or modified by the installer;
5. `.agents/agents/reviewer-<lens>.md` is repo-local or plugin-local custody, and `reviewer-marketplace.md` is not installed by the portable installer;
6. repo-local or plugin-local `.agents/agents/` staging is a consumer-owned lane distinct from user-global portable installation, and the portable installer neither stages nor installs those repo-local profiles;
7. third-party vendor profiles under pack `assets/profiles/` are a separate deployment lane;
8. user-global portable installation is machine-global downstream state rather than branch-scoped state; `--target` permits isolated scratch installs, and installing unmerged candidate profiles for dogfooding is a deliberate human choice because it affects other sessions and requires restart.

- [x] **Step 3: Run the tests and witness failure**

Run:

```bash
py -3.12 -m pytest skills/selecting-a-subagent/tests/scripts/test_install_profiles.py skills/selecting-a-subagent/tests/behavior/test_profile_packaging_contract.py -q
```

Expected: fail at least because the installer does not currently print a restart warning; the packaging assertions also expose any remaining custody-lane ambiguity in the documentation.

- [x] **Step 4: Implement installer and documentation hardening**

Make the minimum changes:

- In `install_profiles.py`, print a clear restart note after `--apply` adds or updates any profile. Do not change the overwrite policy, exclusion of `reviewer-marketplace.md`, or treatment of unrelated files.
- In `SKILL.md`, `devin-desktop-profile.md`, and `vendor-profile-packaging.md`, document the four lanes in Review Focus item 6 consistently and concisely, including the machine-global nature of user-global portable installation and the deliberate-dogfooding boundary for unmerged candidate profiles. Keep these portable documents consumer-neutral: do not copy this repository's concrete `tools/run.py runtime-agents --apply` command into them. Verify during implementation that `.agents/runbooks/implementing.md` still owns that repo-local operational instruction; update that runbook instead only if the audit finds it missing or wrong.
- Do not wire user-global installation into repository CI; it is machine-local state and unsuitable as a hosted gate.
- Do not change `tools/sync_runtime_agents.py` or `tools/deploy_vendor_profiles.py` unless a test proves their documented behavior wrong.

- [x] **Step 5: Run packaging tests and all selecting-a-subagent tests green**

Run:

```bash
py -3.12 -m pytest skills/selecting-a-subagent/tests -q
```

Expected: pass.

- [x] **Step 6: Do not commit yet**

Run:

```bash
git status --short
```

Expected: all canonical profile, orchestration, installer, packaging documentation, test, and repo-local profile changes are present but uncommitted. This is the end of canonical source editing for the implementation pass. Continue to Task 6 for the single regeneration and coupled implementation commit.

### Task 6: Regenerate and commit the coupled implementation

**Files:**
- Modify: `dist/plugins/superpowers-plus/skills/selecting-a-subagent/**` (generated only)
- Modify: `dist/plugins/superpowers-plus/skills/requesting-code-review/**` (generated only)
- Possibly modify: `src/plugin-definitions/superpowers-plus/files/references/upstream-divergence.md` if the final diff creates a new intentional upstream divergence not already recorded

**Interfaces:**
- Consumes: all canonical source, test, documentation, and repo-local profile changes from Tasks 1-5.
- Produces: synchronized canonical/generated output and one coupled implementation commit that the tracked hook can validate.

- [x] **Step 1: Inspect the source diff before regeneration**

Run:

```bash
git status --short
git diff --check
git diff --stat
```

Expected: only intended canonical source, tests, repo-local profile, installer, documentation, and plan/roadmap changes are present; no generated files have been hand-edited.

- [x] **Step 2: Audit intentional upstream divergence before regeneration**

Compare the final source diff with `src/plugin-definitions/superpowers-plus/files/references/upstream-divergence.md`. The existing record already covers plus-only profile routing and Slice 1 timeboxed partial-coverage behavior. Update it only if Slice 2 introduces a new intentional upstream divergence not already represented; do not turn the living record into a changelog. If it is updated, keep the edit minimal and make it before regeneration.

- [x] **Step 3: Regenerate Marketplace output**

Run:

```bash
py -3.12 tools/run.py marketplace --apply
```

Expected: generated `dist/plugins/superpowers-plus/skills/selecting-a-subagent/**` and `dist/plugins/superpowers-plus/skills/requesting-code-review/**` output synchronizes with canonical source. Inspect the diff; do not hand-edit generated files.

- [x] **Step 4: Run focused and generated-output validation**

Run:

```bash
py -3.12 -m pytest skills/selecting-a-subagent/tests skills/requesting-code-review/tests -q
py -3.12 -m pytest tests/repository/test_reviewer_marketplace_profile.py -q
py -3.12 tools/run.py marketplace --check
py -3.12 tools/run.py validate-fast --check
py -3.12 tools/run.py repo-standards-fast --check
git diff --check
```

Expected: all pass. Do not run `tools/run.py ci --check` immediately before the implementation commit; the tracked hook owns the fast candidate lane and hosted CI owns the full exact-head gate.

- [x] **Step 5: Commit the coupled implementation through the tracked hook**

After inspecting `git status --short`, stage the intended canonical source, tests, repo-local profile, divergence record if changed, and generated output. A suitable explicit staging shape is:

```bash
git add skills/selecting-a-subagent skills/requesting-code-review .agents/agents/reviewer-marketplace.md tests/repository/test_reviewer_marketplace_profile.py dist src/plugin-definitions/superpowers-plus/files/references/upstream-divergence.md
git commit -m "Normalize portable profile contracts"
```

Expected: the hook's isolated candidate validation passes and the commit exists without `--no-verify`. If the divergence record was not changed, it simply has nothing to stage. Do not commit plan/roadmap completion bookkeeping in this implementation commit.

### Task 7: Independent review, correction, and completion state

**Files:**
- Modify: implementation files only if review findings require correction
- Modify: `.agents/plans/portable-profile-sanity/roadmap.md`
- Modify: `.agents/plans/portable-profile-sanity/02-full-portable-profile-contract-normalization.md`

**Interfaces:**
- Consumes: Task 6's committed implementation diff.
- Produces: reviewed branch, accurate Slice 2 completion state, and publication handoff evidence.

- [x] **Step 1: Prepare the complete-branch review package**

Use the repository review runbook. Prepare one UTF-8 branch diff package in off-repo scratch with `py -3.12 <runtime-skill-path-for-subagent-workspace>/scripts/review_package.py --apply .agents/plans/portable-profile-sanity/02-full-portable-profile-contract-normalization.md <merge-base> <head>`, using the printed path in reviewer dispatches. Supply the design, roadmap, plan, complete branch diff package path, and PR-style description context in each reviewer dispatch. Do not ask reviewers to regenerate the diff.

- [x] **Step 2: Obtain independent review**

Dispatch applicable lenses from actual changed surfaces, expectedly including `reviewer-skills` for skill/profile markdown, `reviewer-scripts` for installer/test changes, `reviewer-marketplace` for generated Marketplace output and pack parity, `reviewer-simplicity` if normalization introduces repeated machinery, and a whole-branch reviewer with an explicit time budget.

Because this branch's updated portable profiles are not yet merged or installed, do not install them into the machine-global profile directory for review and do not claim the new contract behavior is already enforced by the runtime; evaluate it as source text. The pre-existing runtime `reviewer-marketplace` lens may still review generated Marketplace output because its marketplace checklist is unchanged, but the changed profile contract itself must be reviewed as source text. Do not treat partial coverage as clean complete evidence.

Require review of:

- input/requiredness and mode-specific contract consistency;
- workflow-override and coverage-truth boundaries;
- terminal grammar, including focused-lens partial and blocked forms;
- continuation-input scope and the ban on inventing unsupported continuation inputs;
- loop-breaker preservation and stagnation semantics;
- packaging custody lanes, installer behavior, and restart guidance;
- test quality, negative coverage, and absence of tautological or mere change-detector tests;
- canonical/generated parity;
- scope control and unintended expansion into Slice 3 measurement, model-pin changes, or generator machinery.

- [x] **Step 3: Triage and correct actionable findings**

Fix only current-slice correctness issues. Defer measurement, role-scaled timeboxes, model experiments, and generator machinery to Slice 3 unless a finding shows the Slice 2 contract itself is defective. For genuine behavior gaps, write or update the failing behavior test first. If a correction changes canonical skill source, regenerate Marketplace output again before committing that correction through the tracked hook.

- [x] **Step 4: Re-review the correction diff**

Run exactly one scoped fix re-review for the correction wave. Do not loop indefinitely; apply the repository's review-breaker judgment and surface unresolved material risk.

- [x] **Step 5: Mark Slice 2 completion truthfully**

After implementation and review are complete, update the roadmap row for Slice 2 to `completed` and mark this plan `completed-awaiting-retirement` while keeping it tracked through the completing PR. Record the implementing PR number only if the Draft PR already exists; otherwise leave that column blank for the publication handoff rather than predicting it. Preserve the active roadmap and Slice 3 row. Do not retire this plan or the design in this PR.

- [x] **Step 6: Commit accurate bookkeeping**

Stage only the roadmap and this plan unless correction findings required additional bookkeeping, then commit through the tracked hook. Suggested message:

```bash
git commit -m "Complete portable profile contract normalization"
```

Expected: the hook passes. If implementation corrections are present, they belong in their own correction commit or commits rather than being hidden inside bookkeeping.

## Completion and publication boundary

Push `portable-profile-contract-normalization`, open a Draft PR to `main`, verify the remote head SHA equals local HEAD, and require a full hosted validation run green on the exact current head after the current base ref was established before merge consideration. Publication, Ready transition, and merge are handoff actions rather than unchecked implementation tasks in this plan.
