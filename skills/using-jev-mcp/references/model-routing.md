# Model routing with Jev

Use `jev_route_model` only after the task owner authorizes a child and `selecting-a-subagent` has identified the live dispatch contract. The model route is advisory; reasoning effort and context mode remain separate choices.

1. Read the live child model IDs and supported reasoning values. Exclude models or route combinations the runtime cannot invoke. Apply hard policy before the call. In Codex, Astra is not used for subagents under the current cost policy: exclude it from candidates even when the runtime exposes it. Do not let Jev decide whether to relax that rule.
2. If fewer than two eligible models remain, choose under `selecting-a-subagent` without a Jev call. If the task is underdefined, clarify or shape it before routing.
3. Send `task` as a compact task description and `candidates` as objects with exact live `id` and accurate `description`. Include binding `constraints`; put `priorities` in the intended order when the task establishes them. Set `stakes` by the consequence of choosing an inadequate model, not by task size. Describe cost, latency, context, and tool support only when the runtime or another reliable source actually supplies those facts. Do not infer entitlement from a model name.
4. Accept only a returned candidate ID from the supplied set. Recheck live availability, policy, reasoning, and context restrictions immediately before dispatch. A supplied model can still conflict with `selecting-a-subagent`'s least escalated adequate rule; when task evidence establishes that conflict, follow the local rule and record why Jev's recommendation was overridden. If the response includes an `escalate` signal, treat it as a prompt to consider the owning workflow's appropriate independent check or human review; it does not authorize a stronger model or add an automatic review requirement. If the result is uncertain, malformed, unavailable, or conflicts with policy, use the existing deterministic/manual route and record why.

For `spawn_agent` with `fork_turns`, `"all"` inherits the parent model and reasoning and cannot enforce a different model. Choose a bounded brief with `"none"` when an override is authorized; do not use a positive turn count. Record the selected model, reasoning, context mode, and whether Jev advised the model choice. A Jev response does not imply the child was launched.

Example request shape (replace descriptions with supported facts for the current runtime):

```json
{
  "task": "Review a cross-boundary concurrency correction with moderate blast radius",
  "candidates": [
    {"id": "gpt-6-luna", "description": "Exposed model for bounded focused work"},
    {"id": "gpt-6.2-sol", "description": "Exposed model for complex or consequential code review"}
  ],
  "constraints": ["Choose the least escalated adequate route"]
}
```
