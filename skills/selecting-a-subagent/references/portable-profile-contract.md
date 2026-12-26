# Portable Profile Contract

This reference is maintainer and orchestrator guidance for the portable subagent profiles. It is not a runtime include. Installed profile bodies must remain self-contained: a reviewer must not need to resolve this file at runtime to know its inputs, report duties, terminal status, loop bounds, or timebox behavior.

## Slice status

Slice 1 implements budgeted whole-branch review for `reviewer-strong` and for `reviewer` when explicitly dispatched with `<review_scope>` as `whole-branch`. Slice 1 also updates `reviewer-fast` only so its status-line consistency check recognizes `blocked` and partial terminal forms in other reviewers' reports.

Target-state behavior for later slices includes broader normalization of implementer, specialist lens, `reviewer-fast`, and `reviewer-fixes` contracts. Do not read this target-state matrix as a claim that those profiles already have a wall-clock budget. In Slice 1, specialist lenses, `reviewer-fast`, and `reviewer-fixes` have no automatic wall-clock budget.

## Applicability matrix

| Profile class | Slice 1 implemented behavior | Target-state behavior |
| --- | --- | --- |
| `reviewer-strong` | Whole-branch timebox, coverage report, partial terminal forms, one scoped continuation | Full contract normalization as needed |
| `reviewer` | Explicit whole-branch timebox, coverage report, partial terminal forms, one scoped continuation | Full contract normalization as needed |
| Specialist lenses | No automatic wall-clock budget | Consistent contract wording; possible role-scaled budgets only after measurement |
| `reviewer-fast` | Recognizes blocked and partial terminal forms in lens reports; no automatic wall-clock budget | Consistent contract wording only after measurement |
| `reviewer-fixes` | No automatic wall-clock budget | Consistent contract wording; possible role-scaled budgets only after measurement |
| Implementers | Unchanged in Slice 1 | Full input/report/terminal/loop-breaker normalization |

## Input conventions

Reviewer input names are literal dispatch placeholders. Slice 1 adds these inputs where applicable:

- `<review_scope>`: exactly `whole-branch` or `focused`; omission means `focused` for `reviewer`.
- `<time_budget_minutes>`: a positive integer number of minutes for one review pass. Automatically budgeted whole-branch passes default to 10 minutes when omitted.
- `<prior_review_report_path>`: path to the prior partial report for a continuation pass.
- `<continuation_scope>`: the unreviewed files or diff sections, omitted checks, and citation-completion needs for a continuation pass.

A time budget never expands a focused assignment into whole-branch coverage.

## Report ownership and workflow overrides

Profiles own strict default report-write and final-response behavior when no explicit workflow contract exists. A dispatching workflow may explicitly supply a workflow-owned report destination, report shape, delivery mechanism, or terminal-status vocabulary. The profile follows that workflow contract for delivery mechanics.

Coverage truth is not overridable. A workflow contract must not make a budget-limited or otherwise incomplete review appear complete. If the workflow terminal vocabulary cannot represent partial coverage, the portable partial terminal forms take precedence for any partial review.

## Terminal grammar

For reviewer profiles that support budgeted passes, use the profile's literal name in the terminal line:

- `reviewer-strong: clean` means complete coverage with no findings.
- `reviewer-strong: N issue(s)` means complete coverage with findings.
- `reviewer-strong: partial - clean` means incomplete coverage with no findings in the covered scope.
- `reviewer-strong: partial - N issue(s)` means incomplete coverage with findings in the covered scope.
- `reviewer-strong: blocked` means required inputs or package prerequisites prevent meaningful review.

The general reviewer uses the same grammar without a suffix after `reviewer`: `reviewer: clean`, `reviewer: N issue(s)`, `reviewer: partial - clean`, `reviewer: partial - N issue(s)`, or `reviewer: blocked`. The `reviewer-<name>` pattern describes suffix-bearing profiles and does not replace the literal `reviewer` forms.

A complete review must never use the partial forms. A budget-limited or otherwise incomplete review must never use the complete forms.

## Timeboxed pass conventions

A budgeted reviewer records a start timestamp before reading inputs. It uses runtime-visible elapsed time when available, otherwise a non-mutating epoch-clock shell read such as `date +%s` or the platform equivalent. That clock read is a narrow exception to reviewer `exec` restrictions. If no clock mechanism exists, the reviewer discloses that enforcement was unavailable rather than claiming the budget was enforced.

Elapsed time is checked only at natural phase boundaries, typically three to six times per pass. The reviewer sizes the prepared diff, prioritizes high-risk and cross-cutting coverage, stops expanding investigation at about 75 percent of the budget, and writes the report immediately at the hard budget.

Every budgeted report includes a `## Coverage` section naming pass type, requested budget, observed elapsed time, clock mechanism, coverage state, reviewed and unreviewed files or `diff --git` sections, checks completed, checks omitted because of budget, and recommended continuation scope. For a complete pass, unreviewed files and omitted checks are `None` with a short confirmation that coverage completed.

## Continuation convention

After a partial initial pass, the orchestrator may dispatch at most one scoped continuation for coverage completion. The continuation receives a fresh `<time_budget_minutes>`, `<prior_review_report_path>`, and `<continuation_scope>`. It does not restart coverage from zero unless it disputes the prior findings or coverage claims. Coverage continuation is separate from fix re-review and does not consume or replace the workflow's fix loop.
