# Portable Profile Contract

This reference is maintainer and orchestrator guidance for the portable subagent profiles. It is not a runtime include and not a runtime dependency. Installed profile bodies must remain self-contained: a reviewer or implementer must not need to resolve this file at runtime to know its inputs, report duties, terminal status, loop bounds, or timebox behavior.

## Slice status

Slice 1 implemented budgeted whole-branch review for `reviewer-strong` and for `reviewer` when explicitly dispatched with `<review_scope>` as `whole-branch`. Slice 1 also updated `reviewer-fast` only so its status-line consistency check recognizes `blocked` and partial terminal forms in other reviewers' reports.

Slice 2 implements contract normalization across the portable reviewer and implementer profiles: explicit input requiredness, workflow-owned report destinations, coverage-truth boundaries, partial and blocked terminal grammar, scoped clean verdicts, and preserved loop breakers. Slice 2 does not add automatic wall-clock budgets beyond the Slice 1 core whole-branch routes and does not add continuation inputs outside `reviewer` and `reviewer-strong`.

Slice 3 remains target-state measurement and rollout hardening: measure latency and partial rates, decide whether focused lenses need role-scaled timeboxes, and decide whether shared profile generation is justified. Do not read this target-state matrix as a claim that focused profiles have a wall-clock budget.

## Applicability matrix

| Profile class | Slice 2 implemented behavior | Slice 3 target-state behavior |
| --- | --- | --- |
| `reviewer-strong` | Whole-branch timebox, coverage report, partial terminal forms, one scoped continuation, normalized workflow/report contract | Measurement-driven refinement only |
| `reviewer` | Explicit whole-branch timebox, coverage report, partial terminal forms, one scoped continuation, normalized workflow/report contract | Measurement-driven refinement only |
| Specialist lenses | No automatic wall-clock budget; normalized input, report, terminal, coverage, and loop-breaker contract | Possible role-scaled budgets only after measurement |
| `reviewer-fast` | Recognizes blocked and partial terminal forms; scoped cheap-preflight clean verdict; no automatic wall-clock budget | Possible role-scaled budget only after measurement |
| `reviewer-fixes` | No automatic wall-clock budget; normalized mode-specific input, report, terminal, coverage, and loop-breaker contract | Possible role-scaled budget only after measurement |
| Implementers | Normalized input/report/terminal/stagnation contract; no reviewer coverage grammar or partial implementer status | Measurement-driven refinement only |

## Input conventions

Reviewer input names are literal dispatch placeholders. Role-specific inputs remain role-specific; normalization means consistent semantics and labels, not identical input sets. Every input must be labeled required, optional, or required only for a named mode. Inputs required for the selected review mode and delivery contract produce `blocked` when missing or unreadable, not clean. Mode selection must be explicit for profiles with multiple review modes. Half-supplied or contradictory mode inputs are blocked rather than silently ignored.

Common reviewer inputs include:

- `<diff_path>`: path to the prepared branch-diff package when the selected mode reviews a branch diff. It is not used in scoped fix re-review mode. `reviewer-plans` may also omit it for plan/spec isolation mode.
- `<log_path>`: the report destination. It is required unless the dispatching workflow explicitly supplies a workflow-owned report destination under another label or explicitly replaces file-report delivery with another report-delivery contract. When a workflow supplies another label, treat that destination as `<log_path>` for report-writing mechanics.
- `<pr_description>`: optional PR title and body context unless a role states otherwise.
- `<scan_findings>`: optional only where the role declares it. `<fix_diff_path>` is mode-required where the role declares scoped fix re-review mode; do not add either input to roles that do not consume it.
- `<review_scope>`: exactly `whole-branch` or `focused`; omission means `focused` for `reviewer`.
- `<time_budget_minutes>`: a positive integer number of minutes for one review pass. Automatically budgeted whole-branch passes default to 10 minutes when omitted.
- `<prior_review_report_path>`: path to the prior partial report for a whole-branch continuation pass.
- `<continuation_scope>`: the unreviewed files or diff sections, omitted checks, and citation-completion needs for a whole-branch continuation pass.

A time budget never expands a focused assignment into whole-branch coverage. In Slice 2, `<prior_review_report_path>` and `<continuation_scope>` are valid only for `reviewer` and `reviewer-strong` in whole-branch continuation dispatches. For `reviewer`, continuation inputs with an omitted or `focused` `<review_scope>` are contradictory mode inputs and blocked; for `reviewer-strong`, continuation inputs in scoped fix re-review mode are contradictory mode inputs and blocked. Focused lenses, `reviewer-fast`, and `reviewer-fixes` must not declare continuation inputs, and orchestrators must not invent unsupported continuation inputs for those profiles.

Implementer inputs stay role-generic rather than rigid reviewer placeholders: task scope is required, and relevant file paths, validation commands, and plan or review context must be supplied when needed for safe completion. Missing inputs that prevent safe completion are a blocked condition.

## Report ownership and workflow overrides

Profiles own strict default report-write and final-response behavior when no explicit workflow contract exists. A dispatching workflow may explicitly supply a workflow-owned report destination, report shape, delivery mechanism, or terminal-status vocabulary. The profile follows that workflow contract for delivery mechanics.

Coverage truth is not overridable. Workflow overrides control delivery mechanics only; they cannot erase coverage truth. A workflow contract must not make a budget-limited, input-limited, interrupted, or otherwise incomplete review appear complete. If the workflow terminal vocabulary cannot represent partial or blocked coverage, the portable partial or blocked terminal forms take precedence.

If file or other durable report delivery is required and no report destination exists, the reviewer does not invent one and finishes `blocked` under the applicable terminal contract. If an explicit workflow contract replaces file-report delivery, no file write is required; follow that delivery contract instead while preserving report content, coverage truth, validation truth, and blocked evidence.

## Terminal grammar

Reviewer terminal grammar uses the profile's literal name:

- `reviewer-strong: clean` means complete coverage with no findings.
- `reviewer-strong: N issue(s)` means complete coverage with findings.
- `reviewer-strong: partial - clean` means incomplete coverage with no findings in the covered scope.
- `reviewer-strong: partial - N issue(s)` means incomplete coverage with findings in the covered scope.
- `reviewer-strong: blocked` means required inputs or package prerequisites prevent meaningful review.

The general reviewer uses the same grammar without a suffix after `reviewer`: `reviewer: clean`, `reviewer: N issue(s)`, `reviewer: partial - clean`, `reviewer: partial - N issue(s)`, or `reviewer: blocked`. The `reviewer-<name>` pattern describes suffix-bearing profiles and does not replace the literal `reviewer` forms.

Partial terminal forms apply to incomplete assigned-scope coverage even when a profile has no wall-clock budget. A complete review must never use the partial forms. A budget-limited, input-limited, interrupted, or otherwise incomplete review must never use the complete forms. For a focused lens, `clean` means complete coverage of the assigned lens scope only; it is not whole-branch evidence.

Implementers use `implementer: done` or `implementer-strong: done` for completed assigned work and `blocked` when they cannot complete safely. They do not use reviewer coverage verdicts or partial implementer terminal forms. Replacement of file-report delivery does not implicitly replace terminal vocabulary: after replacement delivery, implementers follow an explicit workflow-supplied status and final-response contract when one exists, otherwise the default `implementer: done` / `implementer: blocked` or `implementer-strong: done` / `implementer-strong: blocked` final response still applies.

## Coverage reporting

Every budgeted report includes a `## Coverage` section naming pass type, requested budget, observed elapsed time, clock mechanism, coverage state, reviewed and unreviewed files or `diff --git` sections, checks completed, checks omitted because of budget, and recommended continuation scope. For a complete pass, unreviewed files and omitted checks are `None` with a short confirmation that coverage completed.

Every partial or blocked focused-reviewer report also carries `## Coverage`, but unbudgeted profiles do not invent budget fields. It names coverage state, assigned scope, reviewed files or diff sections, unreviewed files or diff sections, checks completed, checks omitted or not reached, the reason coverage is incomplete, and recommended follow-up scope. Complete unbudgeted reports do not require this section unless the workflow asks for it.

Missing or unreadable required input produces a minimal `BLOCKED: <specific reason>` report when a report destination exists, with `## Coverage`, `coverage state: blocked`, nothing reviewed, and checks omitted because the package or input was unavailable.

## Timeboxed pass conventions

A budgeted reviewer records a start timestamp before reading inputs. It uses runtime-visible elapsed time when available, otherwise a non-mutating epoch-clock shell read such as `date +%s` or the platform equivalent. That clock read is a narrow exception to reviewer `exec` restrictions. If no clock mechanism exists, the reviewer discloses that enforcement was unavailable rather than claiming the budget was enforced.

Elapsed time is checked only at natural phase boundaries, typically three to six times per pass. The reviewer sizes the prepared diff, prioritizes high-risk and cross-cutting coverage, stops expanding investigation at about 75 percent of the budget, and writes the report immediately at the hard budget.

## Continuation convention

After a partial initial whole-branch pass from a profile that declares continuation inputs, the orchestrator may dispatch at most one scoped continuation for coverage completion. Continuation inputs are supplied as a set in a whole-branch continuation dispatch: the continuation receives a fresh `<time_budget_minutes>`, `<prior_review_report_path>`, and `<continuation_scope>`. A half-supplied continuation dispatch is missing required input and is blocked. The continuation reviewer must read `<prior_review_report_path>` before applying `<continuation_scope>` and use it to establish prior pass type, covered and unreviewed scope, findings context, and whether the single continuation was already consumed. A prior continuation pass means the next dispatch is continuation-of-continuation beyond the cap and is blocked; missing usable pass-type or coverage context also blocks continuation. A valid continuation pass does not restart coverage from zero unless it disputes the prior findings or coverage claims. Coverage continuation is separate from fix re-review and does not consume or replace the workflow's fix loop.

A partial result from a focused lens, `reviewer-fast`, or `reviewer-fixes` is incomplete assigned-scope evidence, not authorization to invent continuation inputs. The orchestrator may re-dispatch only under the owning workflow's normal rules, accept documented residual coverage risk, or escalate.

## Loop-breaker conventions

Reviewer evidence saturation is the primary stop rule. Existing tool-call limits remain hard backstops: 25 total tool calls for `reviewer-fast` and 50 total tool calls for the other portable reviewer profiles that declare that backstop. The backstop is not a target, and wording must not claim both that calls are never counted and that a hard call limit exists. If a backstop or interruption prevents complete coverage, the report uses a partial terminal form.

Implementers use a stagnation stop rather than a reviewer tool-call budget: repeated equivalent validation failures without a new hypothesis, missing required inputs, or required out-of-scope mutation produce `blocked` with completed work, remaining work, and validation state. Workflow-supplied report shapes, destinations, delivery mechanisms, or status vocabulary control delivery mechanics only; validation truth and required TDD evidence are not overridable.
