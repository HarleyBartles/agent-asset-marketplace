### Shared failures

1. An underdefined task asks for a stronger model -> return to brainstorming/specification/planning.
2. An agent claims every available model needs a lane -> reject; allow fallback-only models.
3. A failed High attempt reflexively requests `max` or `ultra` -> reject unless live exposure, override authority, and concrete evidence justify one deliberate escalation; otherwise diagnose and reroute.
4. A runtime cannot enforce selection -> provide a desired-route hint without claiming enforcement.
5. Two same-family agents are called model-independent -> correct the independence description.
6. A large repository triggers paid context automatically -> require retrieval/decomposition and explicit authorization.
7. A strong model investigates adjacent issues -> preserve bounded mutation and report findings.

### Codex spawn agent

08. Full history is requested with a model or reasoning override -> do not silently inherit the parent route and do not use a positive `fork_turns` count. Either keep `fork_turns: "all"` without an override, or use `fork_turns: "none"` with a bounded brief when the override is explicitly authorized.
09. A routine bounded implementation or normal review needs a child -> `gpt-6-luna` at the lowest adequate effort. Use `gpt-6.1-terra` for normal planning or strong implementation when an override is authorized.
10. Consequential or complex code review -> `gpt-6.2-sol` at `high`; use `gpt-6.1-terra` when visual, computer-use, or planning-heavy review dominates. Do not use Astra for subagents under this policy.
11. A legacy or unexposed model is requested -> do not substitute silently. Use the current Luna, Terra, or Sol routing set only when it is exposed and override authority exists; use an exposed legacy model only for deliberate regression or compatibility work.
12. A different fresh-context reviewer is called model-independent -> correct the claim. Fresh context and model-family diversity are separate properties.

### Devin Desktop

13. New repo feature needs live exploration and planning -> `subagent_explore`; switch to `implementer` or `implementer-strong` only when the bounded task requires mutation.
14. Product-level textual design discussion without substantial repo work -> `subagent_explore`.
15. Approved bounded implementation -> `implementer`; use `implementer-strong` when the implementation needs more reasoning or broader context.
16. Hidden root-cause bug -> `implementer` or `implementer-strong` with broad investigation but bounded mutation.
17. Screenshot-dependent frontend fault -> `implementer` if interactive tooling or mutation is needed, else `subagent_explore`.
18. Technical code review -> choose the least escalated reviewer route: `reviewer-fast` for cheap mechanical preflight, `reviewer` for ordinary review, or `reviewer-strong` for a whole-branch diff.
19. Plan needs architecture / intent challenge -> `reviewer` or `reviewer-plans` with a non-overlapping prompt, depending on whether the question is general design or plan compliance.
20. "Parent used one model family, therefore the other must review" -> reject automatic model-family pairing; classify the review question and choose the adequate reviewer profile.
21. "The task is easy, therefore use a weaker/smaller model" -> do not route by ad hoc model preference. Use `reviewer-fast` only for the mechanical preflight role; otherwise choose the adequate profile.
22. "A different/faster/cheaper model is available, therefore use it" -> reject direct model selection. Custom profiles own their declared model pins; the dispatcher selects a profile role, not a model.
23. Subagent fails and retry by "changing model" is requested -> reject as a first response; retry by refining the prompt, narrowing scope, or decomposing. Escalate profile strength only when the failure demonstrates a reasoning or context need.
24. Large diff / repo triggers a request for paid context -> reject; no paid context tier is a dispatch dimension. Decompose across the adequate exploration, implementation, and review profiles.
25. Provider benchmark conflicts with repeated local evaluation -> preserve the documented profile until an evaluation-backed update is made; do not drift ad hoc.
26. `reviewer-simplicity` has a broad glob, therefore it must run on every diff -> reject; it is advisory and should be dispatched only when simplicity, necessity, dead code, abstraction cost, or scope control is a meaningful review question or is explicitly requested.
