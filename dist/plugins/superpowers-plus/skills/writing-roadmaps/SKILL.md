---
name: writing-roadmaps
description: Use when a goal is too large for one writing-plans plan and requires a sequenced roadmap of consecutive plans.
metadata:
  source-id: writing-roadmaps
  source-path: skills/writing-roadmaps/SKILL.md
  provenance-name: Writing Roadmaps first-party skill
  source-category: first_party
  status: active
  owner: Harley Bartles
  scope: Decompose large goals into roadmaps and execute consecutive plans.
  use_when:
    - writing-plans scope check fails because the spec covers multiple independent subsystems.
    - the human frames a request as a large or epic goal.
    - continuing an existing epic roadmap.
  do_not_use_when:
    - the goal fits a single tight writing-plans plan (see references/scope-notes.md for the one-plan-vs-epic boundary)
    - a substitute for writing-plans on small, well-defined tasks.
  related_skills:
    - writing-plans
    - executing-plans
    - subagent-driven-development
    - brainstorming
  use_after:
    - brainstorming
  use_before:
    - executing-plans
  use_with:
    - writing-plans
    - executing-plans
    - subagent-driven-development
license: MIT
---

# Writing Roadmaps

## Overview

Break large goals into a roadmap of consecutive plans and keep it as a committed, in-flight work log. When the roadmap completes, use `completing-planning-artifacts`; it is not durable repository truth.

## Lane 1 - Start an Epic

1. Read the spec from brainstorming or the human.
2. Verify that a project-sized spec completed the brainstorming builder check, or treat a human-supplied approved spec as the design authority.
3. Create the roadmap in the repository-declared planning home, following its epic organization. Use `.agents/plans/<epic-name>/roadmap.md` only when the repository adopts that convention or declares no other home.
4. Use `writing-plans` to write Plan 1 with roadmap context and Review Focus.
5. Ask the human to review the saved plan before execution, preserving any execution method they already supplied and recording the chosen lane in the plan.
6. Hand off to `executing-plans` or `subagent-driven-development`.

## Lane 2 - Continue an Epic

1. Read the roadmap.
2. Pick the next pending or blocked item.
3. Use `writing-plans` to write the next plan just-in-time, including all prior commits, PRs, worktree state, and learnings.
4. Ask the human to review the saved plan before execution, preserving any execution method they already supplied and recording the chosen lane in the plan.
5. Execute the plan.
6. Update the roadmap only when the remaining sequence, scope, or blockers changed.
7. Repeat until done. Use the executor's final review and verification flow before code review.

## Lane 3 - Split an Oversized Plan

If a plan in progress grows beyond one deliverable, stop writing. **MUST READ:** `references/plan-scope-sizing.md` and use escape hatch 3:

1. Close the current plan file at a clean boundary (end of the last fully scoped task).
2. Create a new plan file for the remaining scope in the same epic directory.
3. Update the epic roadmap table with the new plan, its place in the sequence, and a `Handoff Notes` entry explaining why the split happened.
4. Mark the original plan as `blocked` or `replan` in the roadmap if it cannot continue as written.

This is a fallback for legitimately over-scoped plans. It is not an excuse to create endless epics of tiny plans.

## Roadmap Schema

A markdown table with `#`, `Title`, `Status`, `Plan File`, `Commit`, `PR`, `Notes`. Status values: `pending`, `writing`, `ready`, `executing`, `done`, `blocked`, `replan`.

## Contained and externally blocked scope

When the next slice depends on outside authority, access, service delivery, or another team's decision, split the contained work from the externally blocked work. Put the contained work in the active plan only when it can execute end-to-end, and record the external dependency in `Notes` or `Handoff Notes` with the exact blocker. Do not hide an external wait inside implementation tasks, and do not treat it as a reason to stall unrelated contained plans.

## Blocked Plans

If a plan cannot be made executable through normal writing-plans self-review because a material fact or decision is missing, ask the human one focused question. Do not execute the unresolved plan, reduce scope silently, or invent the missing contract. Update the roadmap only when the answer changes the remaining route.

## Scope Changes

The roadmap is a live look-ahead document. Edit it inline as decisions change the forward path and document the change in `Handoff Notes`. Major structural changes may trigger a quick re-plan via `brainstorming`.

## Boundary cases

If a roadmap item should split into a new epic, a scope change invalidates multiple pending plans, or you are choosing between asking the human and escalating through `risk-gates`, load `references/scope-notes.md` and `references/plan-scope-sizing.md` and follow their guidance.

## Common Mistakes

- Writing all plans upfront. -> Write each plan just-in-time with current context.
- Treating plan length as a readiness score. -> Use writing-plans self-review, human plan review, and the chosen execution lane's verification gates.
- Hiding externally blocked work inside executable tasks. -> Split contained work from external dependencies and record the blocker.
- Skipping human plan review because the roadmap exists. -> Every just-in-time plan still gets reviewed before execution.
