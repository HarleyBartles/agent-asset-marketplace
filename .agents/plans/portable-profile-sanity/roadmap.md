# Portable Profile Sanity Roadmap

**Status:** active
**Design:** `.agents/specs/2026-12-26-portable-profile-sanity-design.md`
**Goal:** Refactor portable subagent profiles into a coherent, testable contract system, beginning with bounded whole-branch review passes and honest partial coverage.

| # | Title | Status | Plan File | Commit | PR | Notes |
| - | ----- | ------ | --------- | ------ | -- | ----- |
| 1 | Contract foundation and whole-branch timeboxing | completed | retired after completion | `0c8c7136a` | #360 | Add contract tests, whole-branch time budgets, partial coverage reports, and one-continuation orchestration. Independent review and focused correction re-review are complete. |
| 2 | Full portable profile contract normalization | completed | [02-full-portable-profile-contract-normalization.md](02-full-portable-profile-contract-normalization.md) |  | #364 | Normalize reviewer/implementer inputs, report contracts, workflow overrides, terminal wording, loop breakers, packaging, and repo-local alignment. Initial independent whole-branch review and correction re-reviews are complete; final fresh-eyes publication review remains an open PR gate. |
| 3 | Measurement and rollout hardening | pending |  |  |  | Measure latency/partial rates, extend pressure coverage, decide whether focused lenses need role-scaled timeboxes, and decide whether profile generation is justified. |

## Handoff Notes

- 2026-12-26: Roadmap created after design approval of the contract-first approach. Plans are written just-in-time. Do not write Plan 2 or Plan 3 in detail until the preceding slice has merged and its evidence is available.
- 2026-12-28: Plan 2 written after Slice 1 merged and portable installed-profile drift was observed and corrected.
- 2026-12-30: Plan 2 executed in the human-selected native lane; implementation, independent review, correction, and local/pre-publication validation are complete. Hosted publication validation and final fresh-eyes publication review remain PR handoff gates, and the plan remains `completed-awaiting-retirement` while PR publication completes. The Commit column records the merge commit after publication, so it remains blank while Draft PR gates are open.
