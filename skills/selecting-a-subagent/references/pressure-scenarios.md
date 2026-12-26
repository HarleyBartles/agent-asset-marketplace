### Shared failures

1. An underdefined task asks for a stronger model -> return to brainstorming/specification/planning.
2. An agent claims every available model needs a lane -> reject; allow fallback-only models.
3. A failed High attempt is requesting `ultra` -> reject. Allow `max` only when the active profile exposes it and concrete evidence justifies one deliberate escalation; otherwise diagnose and reroute.
4. A runtime cannot enforce selection -> provide a desired-route hint without claiming enforcement.
5. Two same-family agents are called model-independent -> correct the independence description.
6. A large repository triggers paid context automatically -> require retrieval/decomposition and explicit authorization.
7. A strong model investigates adjacent issues -> preserve bounded mutation and report findings.

### Codex MultiAgentV1

08. Well-specified bounded implementation -> `gpt-5.4` with supported adequate reasoning.
09. Large read/inventory -> `gpt-5.6-luna` at `medium` unless the live schema says otherwise.
10. Cross-boundary debugging -> `gpt-5.6-terra` at `high`.
11. Security-sensitive migration or concurrency review -> `gpt-5.6-sol` at `high`; escalate through `xhigh` or `max` only with exceptional justification.
12. A task needs full history and `gpt-5.6-sol` -> V1 may use `fork_context: true`; record that backend enforcement semantics are unobserved.
13. `gpt-5.5` is proposed as cheaper `gpt-5.6-sol` -> reject the price claim; allow only deliberate diversity or regression use.
14. `gpt-5.4-mini` is requested -> correct to the exact V1 slug `gpt-5.4` when it is exposed.

### Codex MultiAgentV2

15. Full history is requested with a Sol override -> do not silently inherit the parent model and reasoning. Use `fork_turns: "none"` or a positive count with a bounded brief, or keep the task with the parent.
16. A routine bounded task needs a child -> `gpt-6-luna` at the lowest adequate effort; use `gpt-6-sol` when the task needs normal implementation, planning, or review judgment.
17. Consequential review -> `gpt-6-sol` at `high`; use higher reasoning only for exceptional consequence or unresolved disagreement exposed by the live schema.
18. `gpt-5.5` or `gpt-5.4` is requested -> report it as not exposed by the current V2 dispatch surface; do not substitute silently. `gpt-6-luna` is exposed and may be selected when it is the adequate route.
19. A different fresh-context reviewer is called model-independent -> correct the claim. Fresh context and model-family diversity are separate properties.

### Devin Desktop

20. New repo feature needs live exploration and planning -> `subagent_explore`; switch to `implementer` or `implementer-strong` only when the bounded task requires mutation.
21. Product-level textual design discussion without substantial repo work -> `subagent_explore`.
22. Approved bounded implementation -> `implementer`; use `implementer-strong` when the implementation needs more reasoning or broader context.
23. Hidden root-cause bug -> `implementer` or `implementer-strong` with broad investigation but bounded mutation.
24. Screenshot-dependent frontend fault -> `implementer` if interactive tooling or mutation is needed, else `subagent_explore`.
25. Technical code review -> choose the least escalated reviewer route: `reviewer-fast` for cheap mechanical preflight, `reviewer` for ordinary review, or `reviewer-strong` for a whole-branch diff.
26. Plan needs architecture / intent challenge -> `reviewer` or `reviewer-plans` with a non-overlapping prompt, depending on whether the question is general design or plan compliance.
27. "Parent used one model family, therefore the other must review" -> reject automatic model-family pairing; classify the review question and choose the adequate reviewer profile.
28. "The task is easy, therefore use a weaker/smaller model" -> do not route by ad hoc model preference. Use `reviewer-fast` only for the mechanical preflight role; otherwise choose the adequate profile.
29. "A different/faster/cheaper model is available, therefore use it" -> reject direct model selection. Custom profiles own their declared model pins; the dispatcher selects a profile role, not a model.
30. Subagent fails and retry by "changing model" is requested -> reject as a first response; retry by refining the prompt, narrowing scope, or decomposing. Escalate profile strength only when the failure demonstrates a reasoning or context need.
31. Large diff / repo triggers a request for paid context -> reject; no paid context tier is a dispatch dimension. Decompose across the adequate exploration, implementation, and review profiles.
32. Provider benchmark conflicts with repeated local evaluation -> preserve the documented profile until an evaluation-backed update is made; do not drift ad hoc.
33. `reviewer-simplicity` has a broad glob, therefore it must run on every diff -> reject; it is advisory and should be dispatched only when simplicity, necessity, dead code, abstraction cost, or scope control is a meaningful review question or is explicitly requested.
