# Portable Profile Sanity Roadmap

**Status:** active
**Design:** `.agents/specs/2026-12-26-portable-profile-sanity-design.md`
**Goal:** Refactor portable subagent profiles into a coherent, testable contract system, beginning with bounded whole-branch review passes and honest partial coverage.

| # | Title | Status | Plan File | Commit | PR | Notes |
| - | ----- | ------ | --------- | ------ | -- | ----- |
| 1 | Contract foundation and whole-branch timeboxing | completed-awaiting-retirement | `.agents/plans/portable-profile-sanity/01-contract-foundation-whole-branch-timeboxing.md` | `76b1d0ec2` |  | Add contract tests, whole-branch time budgets, partial coverage reports, and one-continuation orchestration. Independent review and focused correction re-review are complete; PR field intentionally blank until publication. |
| 2 | Full portable profile contract normalization | pending |  |  |  | Normalize reviewer/implementer inputs, report contracts, workflow overrides, terminal wording, loop breakers, packaging, and repo-local alignment. Keep model pins unchanged unless independently justified. |
| 3 | Measurement and rollout hardening | pending |  |  |  | Measure latency/partial rates, extend pressure coverage, decide whether focused lenses need role-scaled timeboxes, and decide whether profile generation is justified. |

## Handoff Notes

- 2026-12-26: Roadmap created after design approval of the contract-first approach. Plans are written just-in-time. Do not write Plan 2 or Plan 3 in detail until the preceding slice has merged and its evidence is available.
