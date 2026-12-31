---
name: requesting-code-review
description: Use when completing tasks, implementing major features, or before merging to verify work meets requirements.
metadata:
  source-id: requesting-code-review
  source-path: skills/requesting-code-review/SKILL.md
  provenance-name: Requesting Code Review first-party skill
  source-category: first_party
  status: active
  owner: Harley Bartles
  use_when:
    - completing a task or major feature, or before merging.
    - subagent-driven-development per-task review is complete and whole-branch review is due.
    - a fresh reviewer perspective will catch issues before they cascade.
  do_not_use_when:
    - before tests pass.
    - no changes exist to review.
    - a substitute for self-review.
  related_skills:
    - selecting-a-subagent
    - conducting-code-review
    - receiving-code-review
    - finishing-a-development-branch
    - subagent-driven-development
    - executing-plans
license: MIT
---

## Provenance

This marketplace-maintained derivative is based on `obra/superpowers` v7.1.0 commit `522986dabe61efd8bee711a6ffe30df679cf6195` under the MIT License. Upstream source is not vendored; this directory contains the maintained Superpowers+ implementation.

# Requesting Code Review

## Bundled helper paths

Resolve helpers owned by subagent-workspace from that skill's active runtime location. In examples, `<runtime-skill-path-for-subagent-workspace>` is a placeholder for the location supplied by the runtime, not a consumer `.agents/skills/` path. If the required helper is not available, stop and report it.

Dispatch a code reviewer subagent to catch issues before they cascade. The reviewer gets precisely crafted context for evaluation — never your session's history.

**Core principle:** Review early, review often.

**First step:** Read this skill's baseline (`references/code-review-baseline.md`). Consult repository-resident review guidance when the repository declares it, following its own entrypoints and paths. If no applicable local guidance exists, continue with the portable baseline.

## When to Request Review

**Mandatory:**

- After completing major feature
- Before merge to main

**Optional but valuable:**

- When stuck (fresh perspective)
- Before refactoring (baseline check)
- After fixing complex bug

**Executing a plan?** subagent-driven-development reviews each task with its own task reviewer, and both it and executing-plans end with one whole-branch review using [code-reviewer.md](code-reviewer.md). Follow their review steps; do not add a review of your own after each task.

## How to Request

**1. Get git SHAs:**

```bash
BASE_SHA=$(git rev-parse HEAD~1)  # or: git merge-base origin/main HEAD
HEAD_SHA=$(git rev-parse HEAD)
```

**2. Dispatch code reviewer subagent:**

Describe the review needed, then consult `selecting-a-subagent` before every reviewer dispatch for the active runtime's profile or model, reasoning, and context route. Fill the template at [code-reviewer.md](code-reviewer.md) with that route. Do not turn a review description into a model or profile name yourself.

**Placeholders:**

- `[DESCRIPTION]` - Brief summary of what you built
- `[PLAN_OR_REQUIREMENTS]` - What it should do
- `[BASE_SHA]` - Starting commit
- `[HEAD_SHA]` - Ending commit
- `[REVIEW_SCOPE]` - exactly `whole-branch` or `focused`
- `[TIME_BUDGET_MINUTES]` - positive integer minutes for one explicitly budgeted review pass, or `None` for an unbudgeted ordinary focused review
- `[PRIOR_REVIEW_REPORT_PATH]` - prior partial report path for a whole-branch continuation pass, or `None`
- `[CONTINUATION_SCOPE]` - unreviewed files or diff sections and omitted checks for a whole-branch continuation pass, or `None`

Supply the actual conducting-code-review skill location, usable runtime/catalog discovery entrypoints, repository/revision, review scope/lens, known capability limits, owned proof scratch and report destination. Fresh context removes conversation history, not access to skills or research. Resource suggestions are starting points. Select a route with actual resource/execution access adequate for the lens; if access is missing, preserve the best available review and recover through attributed dispatcher research or re-dispatch with real access. Require the concise review basis even when clean.

**3. Act on feedback:**

- Fix Critical issues immediately
- Fix Important issues before proceeding
- Note Minor issues for later
- Push back if reviewer is wrong (with reasoning)

## Branch or PR diff review

When the code-review request is about a branch or PR diff, the orchestrator (this session) prepares the review inputs; the reviewer subagent evaluates the prepared package with conducting-code-review and relevant resources.

1. Determine the base ref (`<base>`) and branch (`<branch>`).
2. Generate the review package as UTF-8 without a BOM with `py -3 <runtime-skill-path-for-subagent-workspace>/scripts/review_package.py --apply - <base> <branch> <diff_path>`. Use `-` for no plan file; `diff_path` is optional and the script prints the path it wrote.
3. If the review object is a PR, capture the PR title and body into `<pr_description>` (e.g. with `gh pr view <number> --json title,body` or `mcp_call_tool`).
4. Describe whether the review covers the whole branch or PR, an ordinary change, or a focused fix. Consult `selecting-a-subagent` before every reviewer dispatch to choose the active runtime's route, then dispatch with the prepared inputs. A request for a strong or whole-branch review does not itself select a profile, model, or reasoning level.

Inputs to pass to the subagent:

- `<diff_path>` — the prepared diff file.
- `<pr_description>` — the PR title/body and any linked issue/spec context (optional).
- `<base>` and `<branch>` — the base and head refs (optional, for extra verification).
- `<review_scope>` — exactly `whole-branch` or `focused`; omission means focused.
- `<time_budget_minutes>` — positive integer minutes for one explicitly budgeted review pass. For whole-branch review, state the chosen budget explicitly even when the choice is the default `10`; when omitted by a direct profile dispatch, the profile defaults to 10 minutes. An unbudgeted ordinary focused review uses `None`; do not invent a budget merely to satisfy the field.
- `<prior_review_report_path>` — the prior partial report path for a whole-branch continuation pass, or `None` for an initial pass.
- `<continuation_scope>` — the unreviewed files or diff sections and omitted checks for a whole-branch continuation pass, or `None` for an initial pass.

The subagent uses the package and relevant context, cites files and lines, and protects reviewed source/index/revision. Focused tests and disposable proofs remain permitted under conducting-code-review. Include the shared skill/resource entrypoints, limits, scratch and report destination with the inputs above.

### Interpreting partial coverage

A `partial` review is not complete and is not clean evidence of whole-branch coverage. It means the reviewer covered part of the assigned scope and disclosed what remains. Partial terminal forms are part of the general portable reviewer contract, not only budgeted whole-branch reviews. A focused lens clean verdict covers only the assigned lens scope and is not whole-branch evidence.

Continuation inputs are supported in this slice only by `reviewer` and `reviewer-strong`, and only for whole-branch continuation dispatches. The orchestrator must not dispatch continuation inputs for `reviewer` with an omitted or `focused` `<review_scope>`; if supplied, the profile treats them as contradictory mode inputs and finishes blocked. For those profiles, the orchestrator may dispatch at most one coverage continuation with a fresh budget, the prior report path, and a continuation scope limited to the unreviewed diff sections or omitted checks. This coverage continuation is separate from fixing findings and does not consume or replace the ordinary fix/re-review loop. After the continuation, either establish complete combined coverage from the reports or document residual coverage risk and escalate the decision rather than treating the branch as fully reviewed.

Do not invent unsupported continuation inputs for focused lenses, `reviewer-fast`, or `reviewer-fixes`. A partial result from one of those profiles is incomplete assigned-scope evidence; re-dispatch only under the owning workflow's normal rules, accept documented residual coverage risk, or escalate. Automatic wall-clock budgeting remains limited to `reviewer-strong` whole-branch review and `reviewer` with review_scope=whole-branch. Slice 3 measurement, not Slice 2, decides any role-scaled timeboxes or generation machinery.

Use the prepared-diff prompt template at [reviewer-prompt.md](reviewer-prompt.md).

## Common Rationalizations

| Excuse                                                                 | Reality                                                                                                                                                                                                                               |
| ---------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| "I'll just review the diff myself instead of dispatching a reviewer"   | You're the coordinator — reviewing the diff inline burns the context window you need to keep driving the work. Dispatch a reviewer subagent: the diff and the evaluation live in its context, and only the findings come back to you. |
| "The reviewer needs my whole session history to understand the change" | Hand it precisely crafted context, never your session's history. That keeps the reviewer on the work product, not your thought process.                                                                                               |

## Red Flags

**Never:**

- Skip review because "it's simple"
- Ignore Critical issues
- Proceed with unfixed Important issues
- Argue with valid technical feedback

**If reviewer wrong:**

- Push back with technical reasoning
- Show code/tests that prove it works
- Request clarification

See templates at [code-reviewer.md](code-reviewer.md) for commit-range review and [reviewer-prompt.md](reviewer-prompt.md) for prepared branch/PR diff review.

Before requesting review on a PR or changing its draft state, follow repository-declared PR workflow guidance when it exists, including any local draft-to-ready transition. If no such guidance exists, follow this skill's portable review and publication guidance.
