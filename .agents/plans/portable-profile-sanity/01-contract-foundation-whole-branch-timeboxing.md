# Contract Foundation and Whole-Branch Timeboxing Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use subagent-driven-development or executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement Slice 1 of the portable profile sanity roadmap: bounded whole-branch review passes, honest partial coverage, scoped continuation, and orchestrator handling across portable profiles and template-only runtimes.

**Architecture:** Keep portable Devin profiles self-contained while adding a maintainer-facing contract reference and semantic instruction-contract tests. Embed a compact reviewer-facing contract in whole-branch dispatch templates so runtimes that do not inject Devin profile bodies still receive the same coverage discipline. Update all source surfaces before one marketplace regeneration, then validate canonical/generated parity through the repository hook.

**Tech Stack:** Markdown profile and workflow instructions, Python pytest instruction-contract tests, marketplace generation tooling.

**Execution Strategy:** `executing-plans` - selected by the human after plan review. The contract wording is tightly coupled across profiles, templates, tests, divergence documentation, and generated output; fresh task contexts would pay a high reconstruction cost for little isolation benefit. A whole-branch independent review remains required before publication.

**Status:** completed-awaiting-retirement

**Spec:** `.agents/specs/2026-12-26-portable-profile-sanity-design.md`

## Global Constraints

- The default first-pass whole-branch budget is exactly 10 minutes when `<time_budget_minutes>` is omitted.
- `<time_budget_minutes>` is a positive integer number of minutes and governs one review pass only.
- `<review_scope>` has exactly two legal values, `whole-branch` and `focused`; omission means `focused` for `reviewer`.
- Partial terminal forms are exactly `reviewer-<name>: partial - clean` and `reviewer-<name>: partial - N issue(s)`.
- A partial or budget-limited review must never use the complete terminal forms.
- The default continuation cap is one scoped continuation pass for coverage completion.
- Clock checks use a runtime elapsed-time mechanism if available, otherwise a non-mutating epoch-clock shell read such as `date +%s` or the platform equivalent; if neither exists, disclose unavailable enforcement.
- Check elapsed time only at natural phase boundaries, typically three to six times per pass.
- Profiles remain self-contained at runtime; the contract reference is maintainer/orchestrator guidance, not a runtime include.
- Do not change model pins.
- Do not add automatic wall-clock budgets to specialist lenses, `reviewer-fast`, or `reviewer-fixes` in this slice.
- Do not commit source-only intermediate states that make generated marketplace output stale. Complete all canonical source edits first, regenerate once, and commit the coupled source-plus-generated result through the tracked hook.
- Update the Superpowers+ upstream-divergence living record in the same change.

## Review Focus

- A focused `reviewer` dispatch includes `<time_budget_minutes>` but omits `<review_scope>`; the reviewer must not expand the assignment into whole-branch coverage. Pinned by Task 1's activation test.
- A template-only runtime does not inject portable profile bodies; the child still receives budget, clock, coverage, and partial-disclosure duties. Pinned by Task 2's template contract test.
- The first pass returns `partial - 3 issue(s)`; the orchestrator owes both a fix wave for findings and one coverage continuation, neither consuming the other. Pinned by Task 3's SDD orchestration test.
- `executing-plans` has no subagent tool; one in-session continuation may complete coverage, but the ledger and final message must disclose lack of fresh-context independence. Pinned by Task 4's self-review test.
- No clock mechanism is available; the report must disclose unavailable wall-clock enforcement rather than claiming the budget was enforced. Pinned by Task 1's clock test and Task 2's template test.

## Plan ingress

The implementation base is branch head `8405ca551`, which contains the approved design and roadmap. The completed `.agents/plans/2026-12-26-resource-closeout-review-fixes.md` artifact was retired in that first slice commit after PR #359 merged; no other completed planning artifacts require retirement. `.agents/plans/portable-profile-sanity/roadmap.md` is active and this file is Plan 1.

---

### Task 1: Portable profile contract and whole-branch profile assets

**Files:**
- Create: `skills/selecting-a-subagent/tests/behavior/test_timeboxed_review_contract.py`
- Create: `skills/selecting-a-subagent/references/portable-profile-contract.md`
- Modify: `skills/selecting-a-subagent/assets/reviewer-strong.md`
- Modify: `skills/selecting-a-subagent/assets/reviewer.md`
- Modify: `skills/selecting-a-subagent/assets/reviewer-fast.md`
- Modify: `skills/selecting-a-subagent/SKILL.md`

**Interfaces:**
- Consumes: the design's Contract architecture, Whole-branch timeboxing design, and Testing and validation sections.
- Produces: input names `<review_scope>`, `<time_budget_minutes>`, `<prior_review_report_path>`, and `<continuation_scope>`; the terminal grammar; the `## Coverage` field names; and the maintainer-facing contract reference used by later orchestrator tasks.

- [x] **Step 1: Write the failing portable-profile instruction-contract tests**

Create `test_timeboxed_review_contract.py` with whitespace/case-normalizing helpers following `skills/finishing-a-development-branch/tests/behavior/test_resource_closeout_contract.py`. Define `SKILL_ROOT`, `ASSETS`, `REFERENCES`, `_norm(path)`, and `_require(text, *fragments)` locally in the test file. Include these tests and assertions:

```python
def test_whole_branch_profiles_define_budget_inputs_and_activation() -> None:
    strong = _norm(ASSETS / "reviewer-strong.md")
    reviewer = _norm(ASSETS / "reviewer.md")
    for text in (strong, reviewer):
        _require(text, "<time_budget_minutes>", "positive integer", "10 minutes", "whole-branch")
    _require(reviewer, "<review_scope>", "whole-branch", "focused", "omission means focused", "never expands")
    _require(strong, "<fix_diff_path>", "not automatically budgeted", "scoped fix re-review")


def test_timebox_clock_exhaustion_and_coverage_contract() -> None:
    for path in (ASSETS / "reviewer-strong.md", ASSETS / "reviewer.md"):
        text = _norm(path)
        _require(
            text,
            "start timestamp",
            "before reading",
            "date +%s",
            "platform equivalent",
            "narrow exception",
            "enforcement was unavailable",
            "natural phase boundaries",
            "three to six",
            "75 percent",
            "hard budget",
            "## coverage",
            "pass type",
            "requested budget",
            "observed elapsed",
            "clock mechanism",
            "coverage state",
            "diff --git",
            "checks completed",
            "checks omitted because of budget",
            "recommended continuation scope",
            "explicitly budgeted focused",
            "fix-review pass",
            "for a complete pass",
            "none",
        )


def test_partial_terminal_grammar_is_distinct_and_complete_forms_are_preserved() -> None:
    expectations = {
        "reviewer-strong.md": "reviewer-strong",
        "reviewer.md": "reviewer",
    }
    for filename, name in expectations.items():
        text = _norm(ASSETS / filename)
        _require(text, f"{name}: clean", f"{name}: n issue(s)", f"{name}: partial - clean")
        _require(text, f"{name}: partial - n issue(s)", f"{name}: blocked", "never use the complete")
    strong = _norm(ASSETS / "reviewer-strong.md")
    _require(strong, "repeated whole-branch", "completed coverage")


def test_continuation_inputs_and_single_coverage_continuation() -> None:
    for path in (ASSETS / "reviewer-strong.md", ASSETS / "reviewer.md"):
        text = _norm(path)
        _require(
            text,
            "<prior_review_report_path>",
            "<continuation_scope>",
            "fresh <time_budget_minutes>",
            "does not restart coverage from zero",
            "unless it disputes",
            "separate",
            "fix re-review",
            "one scoped continuation",
        )


def test_workflow_override_cannot_erase_coverage_truth() -> None:
    for path in (ASSETS / "reviewer-strong.md", ASSETS / "reviewer.md"):
        text = _norm(path)
        _require(text, "workflow", "coverage truth", "not overridable", "partial", "take precedence")


def test_reviewer_fast_accepts_blocked_and_partial_status_lines_without_budget() -> None:
    text = _norm(ASSETS / "reviewer-fast.md")
    _require(text, "blocked", "partial -", "legitimate terminal")
    assert "<time_budget_minutes>" not in text


def test_focused_lenses_do_not_receive_automatic_wall_clock_budgets() -> None:
    for name in ("reviewer-fixes", "reviewer-plans", "reviewer-scripts", "reviewer-security", "reviewer-simplicity", "reviewer-skills"):
        text = _norm(ASSETS / f"{name}.md")
        assert "<time_budget_minutes>" not in text


def test_contract_reference_and_selector_explain_implemented_vs_target_state() -> None:
    reference = _norm(REFERENCES / "portable-profile-contract.md")
    selector = _norm(SKILL_ROOT / "SKILL.md")
    _require(reference, "maintainer", "orchestrator", "not a runtime include", "implemented", "target-state")
    assert "reviewer-fast" in reference and "wall-clock budget" in reference
    _require(selector, "portable-profile-contract.md", "time_budget_minutes", "review_scope", "partial", "continuation")
    _require(selector, "does not authorize delegation")
```

- [x] **Step 2: Run the portable-profile tests to verify they fail**

Run: `py -3 -m pytest skills/selecting-a-subagent/tests/behavior/test_timeboxed_review_contract.py -q`

Expected: FAIL because the contract reference, inputs, partial grammar, timebox procedure, and reviewer-fast acceptance do not exist yet. Record the failing test names in scratch or the session transcript; do not commit a test-result receipt.

- [x] **Step 3: Implement the maintainer-facing portable profile contract reference**

Create `skills/selecting-a-subagent/references/portable-profile-contract.md`. Keep it concise and structured as maintainer/orchestrator guidance, not runtime-include instructions. Cover:

- self-contained profile rule;
- input conventions and exact Slice 1 input names;
- report artifact ownership and workflow-override precedence;
- terminal grammar, including partial and blocked states;
- time-budget, clock, coverage, and continuation conventions;
- an applicability matrix that marks Slice 1 implemented behavior separately from target-state behavior for implementers, `reviewer`, `reviewer-strong`, specialist lenses, `reviewer-fast`, and `reviewer-fixes`.

- [x] **Step 4: Implement budgeted whole-branch review in `reviewer-strong.md`**

Using the design as authority, add the new inputs and self-contained sections for activation, clock procedure, coverage planning, budget exhaustion, `## Coverage`, continuation passes, workflow-override coverage truth, and expanded terminal grammar. State explicitly that the epoch-clock read is a narrow exception to reviewer `exec` restrictions and does not permit other uses outside the existing non-mutating boundaries. Require `None` entries plus a short completion confirmation for a complete pass, and apply the same coverage section to an explicitly budgeted fix-review pass without expanding its scope. Preserve the existing checklist, model pin, report-write `write` tool requirement, 50-tool hard backstop, missing-package blocked behavior, and scoped `<fix_diff_path>` semantics. Reconcile the repeated whole-branch stop condition so `reviewer-strong: clean` is valid only when that pass completed coverage.

- [x] **Step 5: Implement budgeted whole-branch review in `reviewer.md`**

Add `<review_scope>`, `<time_budget_minutes>`, `<prior_review_report_path>`, and `<continuation_scope>`. Implement the same budget/clock/coverage/continuation/terminal rules for explicit `<review_scope> = whole-branch` dispatches, including `reviewer: blocked` when required inputs or package prerequisites prevent meaningful review. Keep focused review unbudgeted by default and state that a budget never expands focused scope; if an orchestrator explicitly budgets a focused pass, carry the same coverage section for that assigned focused scope only. Preserve the existing focused-review role, model pin, 50-tool backstop, and workflow-contract fallback while adding the coverage-truth limit.

- [x] **Step 6: Update `reviewer-fast.md` status-line recognition only**

Change checklist item 4 so `reviewer-<name>: blocked` and `reviewer-<name>: partial - ...` are legitimate report endings. Do not add a wall-clock budget, time inputs, or coverage-pass duties to `reviewer-fast`.

- [x] **Step 7: Update `selecting-a-subagent/SKILL.md` routing guidance**

Link `references/portable-profile-contract.md` in the maintainer/orchestrator guidance. In the common custom profile dispatch section, explain that whole-branch dispatches must state `time_budget_minutes`, pass `review_scope` when using `reviewer`, interpret partial terminal forms, and pass `<prior_review_report_path>` plus `<continuation_scope>` for a continuation. Preserve the warning that routing does not authorize delegation. Do not change model routing or the Codex profile mapping.

- [x] **Step 8: Run the portable-profile tests to verify they pass**

Run: `py -3 -m pytest skills/selecting-a-subagent/tests/behavior/test_timeboxed_review_contract.py -q`

Expected: PASS.

Do not commit yet; generated marketplace output would be stale and the tracked hook would fail.

### Task 2: Requesting-code-review whole-branch dispatch contract

**Files:**
- Create: `skills/requesting-code-review/tests/behavior/test_timeboxed_whole_branch.py`
- Modify: `skills/requesting-code-review/SKILL.md`
- Modify: `skills/requesting-code-review/code-reviewer.md`
- Modify: `skills/requesting-code-review/reviewer-prompt.md`

**Interfaces:**
- Consumes: Task 1's input names, coverage fields, terminal grammar, and one-continuation rule.
- Produces: template placeholder names `REVIEW_SCOPE`, `TIME_BUDGET_MINUTES`, `PRIOR_REVIEW_REPORT_PATH`, and `CONTINUATION_SCOPE` in each template's existing delimiter style, plus template coverage output requirements consumed by SDD and executing-plans.

- [x] **Step 1: Write the failing requesting-code-review orchestration tests**

Create `test_timeboxed_whole_branch.py` with normalized-text helpers. Define `SKILL`, `CODE_REVIEWER`, `REVIEWER_PROMPT`, `_norm(path)`, and `_require(text, *fragments)` locally. Include:

```python
def test_branch_diff_dispatch_inputs_include_scope_budget_and_continuation() -> None:
    text = _norm(SKILL)
    _require(text, "time_budget_minutes", "review_scope", "whole-branch", "prior", "continuation scope")


def test_templates_embed_reviewer_facing_timebox_and_coverage_contract() -> None:
    for path in (CODE_REVIEWER, REVIEWER_PROMPT):
        text = _norm(path)
        _require(
            text,
            "timeboxed whole-branch coverage",
            "review_scope",
            "time_budget_minutes",
            "prior_review_report_path",
            "continuation_scope",
            "start timestamp",
            "date +%s",
            "platform equivalent",
            "enforcement",
            "natural phase boundaries",
            "three to six",
            "75 percent",
            "hard budget",
            "### coverage",
            "pass type",
            "requested budget",
            "observed elapsed",
            "clock mechanism",
            "coverage state",
            "checks omitted because of budget",
            "recommended continuation scope",
        )


def test_templates_represent_partial_coverage_in_assessment() -> None:
    for path in (CODE_REVIEWER, REVIEWER_PROMPT):
        text = _norm(path)
        _require(text, "coverage:", "complete", "partial", "blocked", "ready to merge")
        _require(text, "partial coverage", "never", "complete")
        _require(text, "partial terminal", "take precedence")


def test_orchestrator_interprets_partial_and_caps_continuation() -> None:
    text = _norm(SKILL)
    _require(text, "partial", "not complete", "at most one", "fresh budget", "prior report")
    _require(text, "separate from fixing findings", "residual coverage risk")
    assert "escalate" in text or "escalation" in text
```

- [x] **Step 2: Run the requesting-code-review tests to verify they fail**

Run: `py -3 -m pytest skills/requesting-code-review/tests/behavior/test_timeboxed_whole_branch.py -q`

Expected: FAIL because the placeholders, compact template contract, and continuation interpretation do not exist yet.

- [x] **Step 3: Update `requesting-code-review/SKILL.md`**

Add `[REVIEW_SCOPE]` and `[TIME_BUDGET_MINUTES]` to the dispatch guidance and branch/PR input list. Require explicit budget selection for whole-branch review, with 10 as the default when no reason exists to choose otherwise. Add a concise partial-coverage interpretation section: partial is not complete/clean; the orchestrator may dispatch at most one coverage continuation with a fresh budget, prior report path, and continuation scope; continuation is separate from fixing findings; after that either complete combined coverage exists or residual risk must be documented/escalated.

- [x] **Step 4: Embed the compact reviewer-facing contract in both templates**

Update `code-reviewer.md` and `reviewer-prompt.md` without removing their existing review-method, resource, declined-to-judge, or action-boundary contracts. Add placeholders named `REVIEW_SCOPE`, `TIME_BUDGET_MINUTES`, `PRIOR_REVIEW_REPORT_PATH`, and `CONTINUATION_SCOPE`, using each file's existing delimiter style (`[NAME]` in `code-reviewer.md`, `<name>` in `reviewer-prompt.md`).

Add a `Timeboxed whole-branch coverage` section that applies when the dispatch is whole-branch. Use these exact behavioral decisions:

- one review pass is bounded by `[TIME_BUDGET_MINUTES]` minutes;
- record a start timestamp before reading inputs;
- use runtime elapsed time when available, otherwise a non-mutating epoch-clock shell read such as `date +%s` or the platform equivalent;
- if no clock mechanism exists, disclose unavailable enforcement;
- check elapsed time only at natural phase boundaries, typically three to six times;
- size the diff and prioritize high-risk/cross-file/security/test/source-generated/lens-conflict surfaces;
- stop expanding at about 75 percent and write immediately at the hard budget;
- incomplete coverage must be disclosed as partial, never implied complete.

Add a required `### Coverage` output block with the design's exact fields: pass type, requested budget, observed elapsed time, clock mechanism, coverage state, reviewed files or diff sections, unreviewed files or diff sections, checks completed, checks omitted because of budget, and recommended continuation scope.

In the assessment, add a separate `Coverage: [Complete | Partial | Blocked]` line rather than overloading `Ready to merge?`. State that a portable reviewer profile's exact partial terminal line takes precedence when that profile supplies one.

- [x] **Step 5: Run the requesting-code-review tests to verify they pass**

Run: `py -3 -m pytest skills/requesting-code-review/tests/behavior/test_timeboxed_whole_branch.py -q`

Expected: PASS.

Do not commit yet.

### Task 3: SDD final-review continuation handling

**Files:**
- Create: `skills/subagent-driven-development/tests/behavior/test_final_review_timeboxing.py`
- Modify: `skills/subagent-driven-development/references/final-review.md`
- Modify: `skills/subagent-driven-development/SKILL.md`

**Interfaces:**
- Consumes: Task 2's template placeholders and coverage assessment.
- Produces: SDD final-review rules for explicit budget, partial interpretation, one coverage continuation, and separation from the single fix wave.

- [x] **Step 1: Write the failing SDD final-review tests**

Create `test_final_review_timeboxing.py` with normalized-text helpers. Define `SKILL`, `FINAL_REVIEW`, `_norm(path)`, and `_require(text, *fragments)` locally. Include:

```python
def test_sdd_final_review_states_explicit_budget_and_whole_branch_scope() -> None:
    combined = f"{_norm(FINAL_REVIEW)} {_norm(SKILL)}"
    _require(combined, "time_budget_minutes", "10", "review_scope", "whole-branch")


def test_sdd_partial_review_is_not_clean_and_gets_one_coverage_continuation() -> None:
    text = _norm(FINAL_REVIEW)
    _require(text, "partial final review", "not clean", "at most one", "fresh budget", "prior report")
    _require(text, "unreviewed", "omitted checks", "citation")


def test_sdd_continuation_is_separate_from_single_fix_wave() -> None:
    text = _norm(FINAL_REVIEW)
    _require(text, "does not consume or replace", "one fix subagent", "scoped fix re-review")
    _require(text, "either order", "complete combined coverage", "residual coverage risk")
    assert "silently finishing" in text or "surface" in text
```

- [x] **Step 2: Run the SDD tests to verify they fail**

Run: `py -3 -m pytest skills/subagent-driven-development/tests/behavior/test_final_review_timeboxing.py -q`

Expected: FAIL.

- [x] **Step 3: Implement SDD final-review timeboxing**

In `references/final-review.md`, update the whole-branch dispatch paragraph to require explicit `time_budget_minutes` and `review_scope=whole-branch` where needed. Use 10 minutes as the default value to state when no deliberate reason exists to choose a different budget. Add a short partial-coverage procedure after the review-dispatch paragraph and before the fix-wave paragraph:

1. interpret complete and partial coverage separately;
2. findings still go through the existing ONE-fix-subagent wave and exactly one scoped fix re-review;
3. coverage continuation is a separate seat, at most one pass, with fresh budget, `<prior_review_report_path>`, and `<continuation_scope>`;
4. either order is allowed for continuation and fixing;
5. final review is complete only when combined coverage is complete or residual coverage risk is explicitly documented and surfaced.

Update the finish wording so "clean" means complete coverage with no unresolved findings, not a partial clean report. In `SKILL.md`, add one sentence near the final whole-branch model-selection paragraph requiring the final review dispatch to state its time budget and scope.

- [x] **Step 4: Run the SDD tests to verify they pass**

Run: `py -3 -m pytest skills/subagent-driven-development/tests/behavior/test_final_review_timeboxing.py -q`

Expected: PASS.

Do not commit yet.

### Task 4: executing-plans final-review continuation handling

**Files:**
- Create: `skills/executing-plans/tests/behavior/test_executing_plans_final_review_timeboxing.py`
- Modify: `skills/executing-plans/SKILL.md`

**Interfaces:**
- Consumes: Task 2's template placeholders and coverage assessment.
- Produces: executing-plans rules for explicit whole-branch budgets, partial interpretation, one continuation, and disclosed self-review continuation.

- [x] **Step 1: Write the failing executing-plans tests**

Create `test_executing_plans_final_review_timeboxing.py` with normalized-text helpers. Define `SKILL`, `_norm(path)`, and `_require(text, *fragments)` locally. Include:

```python
def test_executing_plans_final_review_states_budget_scope_and_partial_interpretation() -> None:
    text = _norm(SKILL)
    _require(text, "time_budget_minutes", "whole-branch", "partial coverage", "not mergeable")


def test_executing_plans_continuation_cap_and_residual_risk() -> None:
    text = _norm(SKILL)
    _require(text, "at most one", "coverage continuation", "complete combined coverage", "residual")


def test_executing_plans_self_review_continuation_is_disclosed() -> None:
    text = _norm(SKILL)
    _require(text, "in-session continuation", "ledger", "final message", "author self-review")
    _require(text, "fresh-context independence")
```

- [x] **Step 2: Run the executing-plans tests to verify they fail**

Run: `py -3 -m pytest skills/executing-plans/tests/behavior/test_executing_plans_final_review_timeboxing.py -q`

Expected: FAIL.

- [x] **Step 3: Implement executing-plans final-review timeboxing**

In `skills/executing-plans/SKILL.md`, update the subagent final-review paragraph to state the chosen `time_budget_minutes`, use 10 as the default unless a deliberate reason exists to choose otherwise, and pass `review_scope=whole-branch` where needed. Add partial-coverage handling before findings are sorted: partial is not mergeable merely because no findings exist; at most one coverage continuation may be dispatched with prior report and continuation scope; findings still follow the existing re-grade/fix-pass rules.

Update the no-subagent fallback so the executor performs the same timeboxed pass itself. If partial, it may perform one in-session continuation for the missing scope, but must write both the self-review and coverage-continuation disclosure to the ledger and final message. It must not claim fresh-context independence.

- [x] **Step 4: Run the executing-plans tests to verify they pass**

Run: `py -3 -m pytest skills/executing-plans/tests/behavior/test_executing_plans_final_review_timeboxing.py -q`

Expected: PASS.

Do not commit yet.

### Task 5: Divergence record, marketplace regeneration, and generated parity

**Files:**
- Create: `tests/repository/test_superpowers_plus_timebox_divergence.py`
- Modify: `src/plugin-definitions/superpowers-plus/files/references/upstream-divergence.md`
- Modify generated output under `dist/` only through `py -3 tools/run.py marketplace --apply`

**Interfaces:**
- Consumes: all canonical source changes from Tasks 1-4.
- Produces: current generated install copies and a repository-level test that keeps the intentional upstream-divergence record aligned with timeboxed review behavior.

- [x] **Step 1: Write the failing divergence contract test**

Create `tests/repository/test_superpowers_plus_timebox_divergence.py`:

```python
from pathlib import Path


DIVERGENCE = (
    Path(__file__).resolve().parents[2]
    / "src/plugin-definitions/superpowers-plus/files/references/upstream-divergence.md"
)


def _normalized() -> str:
    return " ".join(DIVERGENCE.read_text(encoding="utf-8").lower().split())


def test_timeboxed_whole_branch_review_is_recorded_as_intentional_divergence() -> None:
    text = _normalized()
    assert "timebox" in text or "timeboxed" in text
    assert "whole-branch" in text
    assert "partial coverage" in text
    assert "continuation" in text
    assert "requesting-code-review" in text
    assert "subagent-driven-development" in text
    assert "executing-plans" in text
```

- [x] **Step 2: Run the divergence test to verify it fails**

Run: `py -3 -m pytest tests/repository/test_superpowers_plus_timebox_divergence.py -q`

Expected: FAIL because the living divergence record does not yet mention the new intentional behavior.

- [x] **Step 3: Update the upstream-divergence living record**

Update `src/plugin-definitions/superpowers-plus/files/references/upstream-divergence.md` minimally and semantically. In the subagent routing/review resources cross-cutting section or the detailed rows for `requesting-code-review`, `subagent-driven-development`, and `executing-plans`, record that Superpowers+ intentionally adds prompt-level whole-branch review timeboxes, explicit partial-coverage reporting, and one scoped continuation pass. Do not turn the record into a changelog or duplicate the full design.

- [x] **Step 4: Run the divergence test to verify it passes**

Run: `py -3 -m pytest tests/repository/test_superpowers_plus_timebox_divergence.py -q`

Expected: PASS.

- [x] **Step 5: Regenerate marketplace output after all source edits are complete**

Run: `py -3 tools/run.py marketplace --apply`

Expected: generated copies under `dist/plugins/superpowers-plus/` mirror the changed canonical skills, references, profiles, and tests. Inspect `git status` and the generated diff for unexpected churn before staging.

- [x] **Step 6: Run focused tests and inspect the complete diff**

Run in order:

```bash
py -3 -m pytest skills/selecting-a-subagent/tests/behavior/test_timeboxed_review_contract.py -q
py -3 -m pytest skills/requesting-code-review/tests/behavior/test_timeboxed_whole_branch.py -q
py -3 -m pytest skills/subagent-driven-development/tests/behavior/test_final_review_timeboxing.py -q
py -3 -m pytest skills/executing-plans/tests/behavior/test_executing_plans_final_review_timeboxing.py -q
py -3 -m pytest tests/repository/test_superpowers_plus_timebox_divergence.py -q
git diff --check
git status --short
```

Expected: all tests PASS, no whitespace errors, and the diff contains only intended canonical, test, divergence, plan/roadmap, and generated outputs.

- [x] **Step 7: Commit the coupled implementation through the tracked hook**

Stage the intended source, tests, divergence record, generated output, and plan updates. Commit without bypassing the hook. Suggested message:

```bash
git commit -m "Timebox whole-branch reviewer passes"
```

Expected: the hook's isolated candidate validation passes and the commit exists. Do not run `py -3 tools/run.py ci --check` immediately before or immediately after this hooked commit; use explicit focused repair/rechecks if the hook fails.

### Task 6: Independent review, correction, and completion state

**Files:**
- Modify: implementation files only if review findings require correction
- Modify: `.agents/plans/portable-profile-sanity/01-contract-foundation-whole-branch-timeboxing.md`
- Modify: `.agents/plans/portable-profile-sanity/roadmap.md`

**Interfaces:**
- Consumes: committed implementation diff.
- Produces: reviewed branch, accurate task completion state, and publication handoff evidence.

- [x] **Step 1: Prepare the review package**

Use the repository review runbook and `py -3 <runtime-skill-path-for-subagent-workspace>/scripts/review_package.py --apply - <base> <branch> <diff_path>` to prepare a review package in off-repo scratch. Include the design, roadmap, plan, complete branch diff, and PR-style description context. Do not ask reviewers to regenerate the diff.

- [x] **Step 2: Obtain independent review**

Dispatch relevant fresh reviewer lenses for the changed surfaces, at minimum plans/contract coherence and skills/prompt robustness, plus a general reviewer for the whole branch. Use the active runtime's selecting-a-subagent route. Because this branch's new profiles are not yet merged or installed, do not claim the new timeboxed profile behavior is already enforced by the runtime; evaluate it as source text.

Require review of:

- coverage-truth and terminal grammar consistency;
- template-only runtime behavior;
- continuation versus fix-loop boundaries;
- workflow-override boundaries;
- test quality and negative coverage;
- canonical/generated parity;
- scope control and unintended expansion into Slice 2;
- upstream-divergence accuracy.

- [x] **Step 3: Triage and correct actionable findings**

Fix only current-slice correctness issues. Defer wider normalization, lens timeboxing, model experiments, generator machinery, and measurement hardening to later roadmap slices unless a finding shows the Slice 1 contract itself is defective. Re-run focused tests and regenerate if source changes affect generated output.

- [x] **Step 4: Re-review corrected diff**

Use a focused fresh reviewer or applicable lens for the correction diff. Do not loop indefinitely; apply the repository's review-breaker judgment and surface unresolved material risk.

- [x] **Step 5: Update completion state and commit bookkeeping**

Mark completed steps in this plan only from witnessed evidence. If implementation and review are complete, mark this plan `completed-awaiting-retirement` and update the roadmap row with the implementation commit and PR when those facts exist. Commit only accurate bookkeeping through the tracked hook. If publication is still pending, leave PR/hosted fields blank rather than predicting them.

## Publication handoff

Publication is handoff evidence rather than an implementation task that keeps this completed plan open. After the final local commit, push `profile-sanity-timeboxing`, create a non-draft PR to `main`, verify the remote head SHA equals local HEAD, wait for hosted checks on that exact SHA, and report the PR URL, head SHA, local validation evidence, review result, hosted check result, and retained limitations. Do not merge unless the user separately authorizes it.
