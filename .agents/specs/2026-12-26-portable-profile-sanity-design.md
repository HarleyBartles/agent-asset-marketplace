# Portable Profile Sanity Design

**Status:** approved
**Date:** 2026-12-26
**Owner:** Harley Bartles
**Roadmap:** `.agents/plans/portable-profile-sanity/roadmap.md`

## Intent

Refactor the portable subagent profiles into a coherent, testable contract system. The immediate user-visible problem is unpredictable whole-branch review latency: a strong review can run long enough that its result arrives after the branch decision it was meant to inform. The underlying problem is broader: profile contracts have grown piecemeal, so report paths, terminal statuses, workflow overrides, loop breakers, partial coverage, and orchestrator interpretation differ by profile.

The desired end state is full profile sanity: each portable implementer and reviewer profile has an intentional input contract, report contract, terminal grammar, workflow-override boundary, loop/time bounds, and model pin; orchestration knows how to interpret those contracts; tests prevent the repeated self-contained profiles from drifting apart.

## Approved decisions

These decisions came from the design conversation and are binding unless the human changes them:

1. The first timeboxing experiment applies to whole-branch reviewers, not every focused lens.
2. The default first-pass wall-clock budget is 10 minutes.
3. `<time_budget_minutes>` is optional in the profile and defaults to 10 when omitted. Orchestrator workflows that dispatch whole-branch review must still state the chosen budget explicitly, even when it is 10.
4. Complete terminal forms remain unchanged. Partial terminal forms are `reviewer-<name>: partial - clean` and `reviewer-<name>: partial - N issue(s)` for suffix-bearing profiles; the general reviewer uses the literal forms `reviewer: partial - clean` and `reviewer: partial - N issue(s)`. `blocked` remains distinct.
5. The portable clock mechanism is a non-mutating `exec` read of `date +%s` at natural phase boundaries unless the runtime exposes a better elapsed-time mechanism. If no clock mechanism exists, the reviewer must disclose that wall-clock enforcement was unavailable rather than claim it was enforced.
6. The default continuation cap is one scoped continuation pass after a partial initial pass. After that, the orchestrator must either accept documented residual coverage risk or escalate the decision.
7. Repeated profile wording follows a hybrid structure: profiles remain self-contained, shared contract expectations are documented and test-enforced, and generation machinery is deferred unless later evidence proves it is needed.
8. Model selection is a separate experiment. This refactor does not change profile model pins merely in the hope that another model is faster.

## Goals

- Make whole-branch review latency visible and bounded at the prompt-contract level.
- Make partial coverage impossible to confuse with complete coverage.
- Tell the orchestrator exactly what was reviewed, what remains unreviewed, and what a continuation should cover.
- Preserve reviewer independence and evidence-based findings; do not make reviewers rubber stamps.
- Normalize workflow-supplied report path, report shape, delivery, and terminal-status handling across portable profiles.
- Preserve strict default terminal contracts when no explicit workflow contract exists.
- Add instruction-contract tests that pin semantic requirements without depending on exact full paragraphs.
- Keep canonical source and generated marketplace output synchronized through normal repository tooling.

## Non-goals

- Do not build platform-enforced wall-clock termination that Devin does not currently expose.
- Do not remove existing tool-call loop breakers.
- Do not make every review exhaustive in one pass.
- Do not change profile model selections as part of the timeboxing experiment.
- Do not turn markdown references into required runtime dependencies for installed profiles. Profiles must remain self-contained after installation.
- Do not redesign Codex dispatch schema or invent unsupported platform capabilities.
- Do not treat user-global installed copies as source; they are downstream installations of canonical marketplace assets.

## Anti-goals

This refactor fails if it:

- allows a partial review to use the same terminal wording as a complete review;
- replaces one unbounded review with an unlimited chain of continuation passes;
- makes clock checks dominate the reviewer's tool usage;
- causes reviewers to stop citing evidence or verifying material claims;
- hides missing access, missing inputs, or incomplete coverage behind an unqualified clean verdict;
- introduces generator machinery before the stable repeated contract is understood.

## Current state found during design

- Most specialist reviewer lenses duplicate inputs, invariants, report-write rules, exact final-response sections, and a 50-tool-call backstop.
- `reviewer-fast` uses a 25-tool-call backstop. No profile currently has wall-clock discipline.
- Many profiles say a partial cited report is better than an infinite loop, but their terminal grammar has no distinct partial state.
- `implementer`, `implementer-strong`, `reviewer`, and `reviewer-fixes` have partial workflow-override reconciliation. Other reviewer profiles mostly retain strict terminal contracts without that reconciliation.
- `requesting-code-review` and subagent-driven development treat final review outcomes as clean, findings, or blocked; they do not define partial coverage or continuation passes.
- No focused test suite currently pins these cross-profile contracts.

## Contract architecture

### Self-contained profiles

Installed profile bodies must remain executable instructions on their own. The canonical contract reference and tests may describe shared expectations, but a reviewer must not need to resolve a relative markdown file at runtime to understand its terminal or report obligations.

### Maintainer-facing contract reference

Add a concise reference under `skills/selecting-a-subagent/references/` that describes the portable profile contract elements:

- required and optional input conventions;
- report artifact ownership and permitted write mechanism;
- workflow-override precedence;
- terminal grammar, including partial and blocked states;
- loop-breaker and time-budget conventions;
- continuation inputs and coverage reporting;
- which elements apply to implementers, general reviewers, whole-branch reviewers, specialist lenses, and fast/fix reviewers.

This reference is maintainer and orchestrator guidance. It is not a runtime include. In Slice 1 it must distinguish implemented behavior from target-state behavior and must not imply that lenses, `reviewer-fast`, or `reviewer-fixes` honor wall-clock budgets before later slices implement them.

### Workflow-override boundary

A dispatching workflow may explicitly supply a workflow-owned report destination, report shape, delivery mechanism, or terminal-status vocabulary. When it does, the profile follows that contract for delivery mechanics. Coverage truth is not overridable: a workflow contract must not make a budget-limited or otherwise incomplete review appear complete. If the workflow terminal vocabulary cannot represent partial coverage, the portable partial terminal forms take precedence for any partial review.

When no explicit workflow contract exists, profiles keep their strict default report-write and one-line terminal contracts.

### Terminal grammar

For reviewer profiles that support budgeted passes, the terminal grammar is:

- `reviewer-<name>: clean` - complete coverage, no findings;
- `reviewer-<name>: N issue(s)` - complete coverage with findings;
- `reviewer-<name>: partial - clean` - incomplete coverage, no findings in the covered scope;
- `reviewer-<name>: partial - N issue(s)` - incomplete coverage with findings in the covered scope;
- `reviewer-<name>: blocked` - required inputs or package prerequisites prevent meaningful review.

Here `<name>` is the profile's own terminal name. For the profile literally named `reviewer`, the partial form is `reviewer: partial - clean` or `reviewer: partial - N issue(s)`.

A complete review must never use the partial forms. A budget-limited or otherwise incomplete review must never use the complete forms. When revising `reviewer-strong`, reconcile its existing repeated whole-branch stop condition with this grammar: a repeated pass may claim `clean` only if that pass completed coverage; otherwise it must use a partial form.

## Whole-branch timeboxing design

### Applicable profiles and activation

`reviewer-strong` is a whole-branch reviewer whenever `<fix_diff_path>` is not supplied. In that mode it uses a budgeted pass by default. A scoped fix re-review using `<fix_diff_path>` is not automatically timeboxed, because focused fix review is outside the first experiment, though the orchestrator may explicitly assign a budget.

`reviewer` supports budgeted whole-branch passes only when the dispatch supplies `<review_scope>` as `whole-branch`. `<review_scope>` has two legal values, `whole-branch` and `focused`; omission means `focused`. Focused uses of `reviewer` remain unbudgeted by default in this slice, and `<time_budget_minutes>` must never be interpreted as permission to expand a focused assignment into whole-branch coverage. This path exists so the orchestrator can deliberately use `reviewer` for smaller whole-branch diffs or as a fallback when `reviewer-strong` is unavailable; it is not the default whole-branch route while `reviewer-strong` is available.

Specialist lenses, `reviewer-fast`, and `reviewer-fixes` do not receive automatic wall-clock budgets in the first implementation slice. Their terminal grammar may be normalized later so later adoption does not require another incompatible syntax change.

### Budget input

`<time_budget_minutes>` is a positive integer number of minutes. If omitted for an automatically budgeted whole-branch pass, the reviewer uses 10. The orchestrator may choose a different value for a very small or very large diff. `requesting-code-review`, subagent-driven development, and `executing-plans` whole-branch dispatches must state the selected value explicitly in the task brief.

The budget governs one review pass. It does not license unlimited continuation passes.

### Clock procedure

Before reading review inputs, the reviewer records a start timestamp. Preferred order:

1. a runtime-visible elapsed-time mechanism, if the active runtime exposes one;
2. a non-mutating `exec` read of `date +%s` on POSIX or Git Bash shells, or the runtime's platform-equivalent epoch-clock read;
3. no enforcement claim: disclose that wall-clock enforcement was unavailable and rely on existing loop breakers.

The narrow `date +%s` clock read is an explicit exception to reviewer `exec` restrictions. It must not be used for any other purpose outside the existing permitted non-mutating queries. Check elapsed time only at natural phase boundaries, typically three to six times in a pass: after coverage planning, after governing inputs or lens logs, when moving from high-risk to broader coverage, and when entering consolidation. Do not check after every tool call.

### Coverage planning

At the start of the pass, size the prepared diff approximately using the prepared package itself: changed file count, approximate diff size, and presence of high-risk surfaces. Do not regenerate the diff.

Allocate the pass approximately as follows:

- 10-15 percent: read governing inputs, lens reports, and construct the coverage plan;
- 45-55 percent: high-risk hunks and cross-file contradictions;
- 20-30 percent: broader coverage;
- final 15-25 percent: citation checks and report writing.

Prioritize:

1. cross-file contradictions and lifecycle/deletion authority;
2. security, privacy, secrets, and exposure boundaries;
3. test-quality gaps and missing negative behavior;
4. source/generated divergence;
5. conflicts between lens reports;
6. contradictions between the diff and PR description, plan, or specification.

Do not re-read broad doctrine or duplicate lens work unless a finding requires it. Treat supplied lens reports as primary evidence for their scopes.

### Budget exhaustion

At about 75 percent of the budget, stop expanding investigation and begin consolidating findings. At the hard budget, finish the current citation check only if needed and write the report immediately.

A partial cited report is better than an unbounded review. The report must not use complete terminal wording when coverage is incomplete.

### Required coverage section

Every budgeted report, and any report whose coverage state is partial or blocked, includes a `## Coverage` section with these fields. This includes the normal budgeted whole-branch pass and any explicitly budgeted focused or fix-review pass; in the latter cases the reviewed/unreviewed scope is the assigned focused or fix scope, not permission to expand coverage:

- pass type: initial or continuation;
- requested budget and observed elapsed time;
- clock mechanism, or explicit disclosure that enforcement was unavailable;
- coverage state: complete, partial, or blocked;
- files or `diff --git` file sections reviewed;
- files or `diff --git` file sections not reviewed;
- checks completed;
- checks omitted because of budget;
- recommended continuation scope.

The minimum coverage unit is the file-level `diff --git` section; hunk identifiers may be added where practical. For a complete pass, unreviewed files and omitted checks are `None` with a short confirmation that coverage completed.

### Continuation passes

When an initial pass is partial, the orchestrator may dispatch one continuation pass with a fresh budget. The continuation inputs are `<prior_review_report_path>` and `<continuation_scope>`; the scope text must identify the unreviewed files or diff sections, the omitted checks, and any findings whose citations need completion. The dispatch must also include a fresh `<time_budget_minutes>`.

A continuation must not restart coverage from zero unless it disputes the prior findings or coverage claims. It uses the same coverage section and terminal grammar.

A continuation pass completes coverage of the unreviewed surface and does not consume or replace the fix/re-review loop for findings already raised; a `<fix_diff_path>` re-review is a separate seat. The orchestrator completes any needed coverage continuation before the single fix wave so late continuation findings are triaged and fixed in that same wave. The one-continuation default applies to coverage completion only.

After one continuation, the branch is strong-review complete only if the combined coverage is complete or the orchestrator explicitly accepts and documents residual coverage risk. A partial result is never interpreted as a clean complete review.

## Orchestrator contract changes

Update these concrete orchestration surfaces in Slice 1:

- `skills/selecting-a-subagent/SKILL.md` and the portable profile contract reference: describe budgeted whole-branch routing, required `review_scope` and `time_budget_minutes` inputs, partial terminal forms, and the `<prior_review_report_path>` / `<continuation_scope>` continuation inputs without making profile availability itself authorize delegation.
- `skills/requesting-code-review/SKILL.md`, `skills/requesting-code-review/code-reviewer.md`, and `skills/requesting-code-review/reviewer-prompt.md`: instruct whole-branch dispatchers to choose and state `time_budget_minutes`, pass `review_scope` where needed, interpret partial terminal forms, and follow the one-continuation default. When these templates are used on runtimes that do not inject portable profile bodies, they must embed the compact reviewer-facing whole-branch contract: budget and clock discipline, coverage planning/exhaustion behavior, the required `## Coverage` section, partial terminal/disclosure rules, and continuation inputs when applicable. Where a template verdict such as `Ready to merge? Yes | No | With fixes` cannot represent partial coverage, the portable partial forms take precedence for coverage truth.
- `skills/subagent-driven-development/references/final-review.md` and the SDD final-review invocation in `skills/subagent-driven-development/SKILL.md`: do not treat a partial whole-branch review as clean. Run at most one scoped continuation before the single fix wave, then either establish complete combined coverage or surface documented residual coverage risk rather than silently finishing.
- `skills/executing-plans/SKILL.md`: state the chosen `time_budget_minutes` in whole-branch dispatches and apply the same partial-coverage interpretation to its final whole-branch review and self-review fallback; a partial result is not mergeable merely because it contains no findings. In the no-subagent self-review fallback, one in-session continuation may complete the missing coverage, but the ledger and final message must still disclose that both passes were author self-review and do not provide fresh-context independence.
- `skills/selecting-a-subagent/assets/reviewer-strong.md` and `skills/selecting-a-subagent/assets/reviewer.md`: implement the profile-facing budget, clock, coverage, terminal, and continuation contract described above, including the new documented inputs.
- `skills/selecting-a-subagent/assets/reviewer-fast.md`: widen its status-line consistency check so `reviewer-<name>: blocked` and `reviewer-<name>: partial - ...` are recognized as legitimate terminal forms. This does not give `reviewer-fast` a wall-clock budget.

Workflow templates that supply their own report or terminal contracts must be checked for compatibility with coverage truth. They do not need to adopt the exact portable wording when they already have an explicit contract, but they must not erase partial coverage.

## Full sanity end state beyond the first slice

The first implementation slice proves the contract foundation and whole-branch timeboxing. Later slices complete the wider sanity goal:

1. Normalize workflow-override, report, input, terminal, and loop-breaker wording across all portable reviewer and implementer profiles where applicable.
2. Align repo-local reviewer profiles such as `reviewer-marketplace` with the same conventions without forcing whole-branch timeboxing onto focused seats.
3. Audit packaging, installation, canonical/dist parity, and profile search-path documentation.
4. Measure latency and partial rates before considering model-route changes.
5. Decide from evidence whether focused lenses need role-scaled timeboxes and whether shared profile generation is justified.

## Testing and validation

The first slice must add focused instruction-contract tests before implementation and demonstrate they fail for the missing behavior. Profile tests live under `skills/selecting-a-subagent/tests/behavior/`; orchestrator tests live under their owning skills' `tests/behavior/` directories, following the existing `requesting-code-review` precedent. Tests should normalize whitespace and case, assert semantic clauses rather than full prose, and cover at least:

- budget input and 10-minute default for automatically budgeted whole-branch review;
- clock-read exception and phase-boundary discipline;
- 75 percent consolidation and hard-budget report behavior;
- exact partial terminal forms and their separation from complete forms;
- required coverage-section fields;
- `<prior_review_report_path>`, `<continuation_scope>`, and the one-continuation default;
- orchestrator handling in `requesting-code-review`, `subagent-driven-development`, `executing-plans`, and `selecting-a-subagent`, including compact reviewer-facing budget/coverage instructions in whole-branch dispatch templates;
- `reviewer-fast` acceptance of `blocked` and partial terminal forms in its consistency check;
- reconciliation of `reviewer-strong`'s repeated whole-branch stop condition with the complete/partial grammar;
- the contract reference's distinction between implemented Slice 1 behavior and target-state behavior;
- negative confirmation that specialist lenses, `reviewer-fast`, and `reviewer-fixes` do not receive automatic wall-clock budgets in this slice.

Validation includes marketplace regeneration, canonical/dist parity, focused tests, the repository gate, independent review, and hosted validation on the published head.

## Builder discretion

The builder may choose exact section placement and concise wording inside profiles, provided the semantic contract is preserved. The builder may choose the exact test helper structure.

The builder may not change model pins, expand automatic timeboxing to focused lenses, remove tool-call backstops, or weaken coverage truth without further human approval.
