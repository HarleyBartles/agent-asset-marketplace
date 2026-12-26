# Final Review and Finish

Part of subagent-driven-development. Every task in the plan is
complete.

Before building the review package, finish the plan's own closing sections.
The last task's brief ends at the first plan-level heading after that task
(`task-brief` names it on stderr when it stops), so nothing from that heading
to the end of the plan was in any task brief. Read those sections in the plan
and run every check they name, comparing each `Expected:` line (dispatching a
fix subagent if a check fails) before starting the final review. Notes the
author wrote about writing or handing off the plan (self-review, execution
handoff) are not steps.

The final whole-branch review gets a package too: run
`bash <runtime-skill-path-for-subagent-driven-development>/scripts/review-package PLAN_FILE MERGE_BASE HEAD`
from the working tree you're executing in (MERGE_BASE = the commit the
branch started from, e.g. `git merge-base main HEAD`) and include the
printed path in the final review dispatch, so the final reviewer reads
one file instead of re-deriving the branch diff with git commands. Dispatch
on the most capable available model (see SKILL.md's Model Selection), using
requesting-code-review's
[code-reviewer.md](../../requesting-code-review/code-reviewer.md). Point it at
the ledger's deferred-minor and parked lines so it can triage which must be
fixed before merge. State `review_scope=whole-branch` and an explicit
`time_budget_minutes` in the dispatch; use `10` minutes when there is no
deliberate reason to choose a different one-pass budget.

### Partial coverage and continuation

Interpret complete and partial coverage separately. A partial final review is
not clean and not complete, even when it reports no findings in the covered
scope. Findings still go through the existing ONE fix subagent wave and
exactly one scoped fix re-review. Coverage continuation is separate from
that fix wave: dispatch at most one coverage-continuation pass with a fresh
budget, `<prior_review_report_path>` set to the prior report, and
`<continuation_scope>` limited to the unreviewed files or diff sections,
omitted checks, and citation-completion needs. This continuation does not
consume or replace the one fix subagent wave or its scoped fix re-review.
Complete any needed coverage continuation before dispatching the one fix
subagent wave, so late continuation findings join the initial findings in
that single fix wave. Final review is complete only when complete combined
coverage is established or residual coverage risk is explicitly documented
and surfaced to your human partner rather than silently finishing.

If the final whole-branch review returns findings, dispatch ONE fix subagent
with the complete findings list — not one fixer per finding.
Per-finding fixers each rebuild context and re-run suites; a real
session's final-review fix wave cost more than all its tasks combined.
Then run exactly one scoped re-review of the fix wave
(`bash <runtime-skill-path-for-subagent-driven-development>/scripts/review-package PLAN_FILE FIX_BASE HEAD`
from the working tree you're executing in, over the fix range,
[re-review-prompt.md](../re-review-prompt.md)).
Adjudicate any residual findings as in the fix loop's breaker
(references/fix-loop.md): park with rulings, or rule on the load-bearing
ones and ledger what you decided. Only the four things that stop a running
plan (top of SKILL.md) stop you here. There is no second fix wave —
residual load-bearing findings surface to your human partner when
finishing-a-development-branch presents the options.

### Finish

Before you delete anything, collect every ledger line containing `Ruling:` —
preflight rulings, parked findings, breaker adjudications, all of them — into
your final message under "Rulings I made", in the order you made them, each
with what it costs if wrong, and every `minor (deferred)` line under
"Deferred minors". Both lists are exhaustive: if the ledger holds a
ruling, the list holds it. That list is the only place the decisions you
took on your human partner's behalf reach them — they read it and rework
whatever you got wrong. A ruling that dies with the workspace was a decision
made in secret.

When the final whole-branch review is clean — meaning complete coverage with no unresolved findings, not merely a partial clean report — and its fixes are merged,
delete this plan's workspace directory after verifying it is the exact
directory printed by `sdd-workspace` for this plan — the git history is
the record now. Sibling directories belong to other plans; leave them
alone.

Use finishing-a-development-branch.
