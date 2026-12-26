For an unknown or non-Codex runtime, do not guess equivalence from model names. Inventory available models and classify them by capability:

```text
planner_orchestrator:
  best included/free model for the task’s reasoning and source access

engineer:
  best included/free software-engineering model

multimodal:
  best included/free model capable of the required visual evidence

technical_reviewer:
  strongest included/free live-source reviewer, preferably fresh context

architecture_intent_challenger:
  optional alternate model only when it offers a genuinely different competent lens

premium_backstop:
  disabled unless explicitly authorized
```

For each available model, capture:

- exact runtime label/slug;
- cost class;
- selectable reasoning levels;
- reasoning ceiling;
- context size;
- text or multimodal capability;
- preferred roles;
- prohibited roles;
- fallback route;
- whether selection can be enforced.

Prefer lowering reasoning on the strongest included model over selecting an older model solely because the task is easy, unless quotas, latency, or evaluation evidence favour the older model.

## Reviewer resources and tools

Apply shared-policy.md's reviewer capability check before dispatch. Supply the concrete reviewer inputs required by the selected profile, including the prepared diff and report destination when required, plus scope/lens, reviewed checkout/revision, and known access limits. When the child lacks the parent's catalog or the owning workflow supplies explicit review-method, resource, or proof-scratch inputs, pass the actual routes in the task brief; do not require a particular review engine. Preserve fresh context without stripping relevant skills or research. Verify actual child access rather than assuming it follows the parent or profile metadata. If needed execution/retrieval is absent, select another adequate exposed access route or provide attributed dispatcher research; otherwise record material coverage limits and request the best available review. This does not change the model/reasoning policy above.
