# Codex Spawn-Agent Profile

Use this profile when the live schema exposes `collaboration.spawn_agent` with `fork_turns`.

## Live contract

The verified child-dispatch shape is:

```
collaboration.spawn_agent({
  task_name: string,
  message: string,
  fork_turns?: "none" | "all",
  model?: string,
  reasoning_effort?: string
})
```

`task_name` accepts lowercase letters, digits, and underscores. Omitting `fork_turns` defaults to `"all"`: the child inherits the parent's history, model, and reasoning effort. `"all"` cannot be combined with a model or reasoning override. Use `fork_turns: "none"` for a self-contained fresh-context brief and whenever an authorized model or reasoning override is needed. This schema accepts only `"all"` and `"none"`; do not use a positive turn count.

Use `functions.list_agent_models` as the live inventory source for model overrides, supported reasoning efforts, and defaults. The schema leaves `model` and `reasoning_effort` as strings, so the live inventory is authoritative over this document.

## Normal routing set

The normal routing set is limited to the latest Luna, Terra, and Sol routes:

| Model           | Exposed reasoning values                         |
| --------------- | ------------------------------------------------ |
| `gpt-6-luna`    | `low`, `medium`, `high`, `xhigh`, `max`          |
| `gpt-6.1-terra` | `low`, `medium`, `high`, `xhigh`, `max`, `ultra` |
| `gpt-6.2-sol`   | `low`, `medium`, `high`, `xhigh`, `max`, `ultra` |

Do not select an unexposed model. Astra models may be exposed by the runtime, but Astra is not used for subagents under this policy. Older Luna, Terra, or Sol generations may also remain exposed; they have no normal route when the current generation is available.

## Override authority

Inherit the parent model and reasoning by default. Do not set a model or reasoning override merely because this profile names a preferred route. Use an override only when the user, applicable repository instructions, or applicable skill instructions explicitly authorize it. The role table below is the preferred route when an override is authorized; it is not itself override authorization.

## Route policy

- `gpt-6-luna` at the lowest adequate effort: normal execution, focused repair, and ordinary review.
- `gpt-6.1-terra` at the lowest adequate effort: normal planning, visual or computer-use-heavy work, and strong implementation.
- `gpt-6.2-sol` at proportionate effort: complex or consequential code review, security review, and adjudication.
- Astra is not used for subagents under this policy. Do not route to Astra merely because it is exposed or because a task is difficult.

Review difficulty, branch size, the word "strong", or a desire for extra confidence does not justify escaping this routing set. A failed attempt does not automatically justify a stronger route; identify the capability need the failure demonstrates before escalating within Luna, Terra, and Sol.

Choose full history only when the inherited parent model and reasoning are adequate. When the task needs another model or a reasoning override and that override is authorized, send a bounded brief with `fork_turns: "none"`; do not silently inherit the parent route.

Fresh context is not model-family diversity. State whether review value comes from fresh context, a different selected model, or deterministic verification.

## Mapping to shared custom-profile roles

These are semantic roles in Codex. The `.md` custom profiles are installed for Devin Desktop and do not pin Codex models. Use the live inventory, override authority, and route policy above before dispatch.

| Shared role           | Preferred Codex route when override is authorized |
| --------------------- | ------------------------------------------------- |
| `reviewer-fast`       | `gpt-6-luna` at `low`                             |
| `reviewer`            | `gpt-6-luna` at `medium`                          |
| `reviewer-strong`     | `gpt-6.2-sol` at `high`                           |
| `reviewer-security`   | `gpt-6.2-sol` at `high`                           |
| `reviewer-skills`     | `gpt-6-luna` at `medium`                          |
| `reviewer-plans`      | `gpt-6.1-terra` at `medium`                       |
| `reviewer-scripts`    | `gpt-6-luna` at `medium`                          |
| `reviewer-simplicity` | `gpt-6-luna` at `medium`                          |
| `reviewer-fixes`      | `gpt-6-luna` at `low` or `medium`                 |
| `implementer`         | `gpt-6-luna` at `medium`                          |
| `implementer-strong`  | `gpt-6.1-terra` at `high`                         |

If the live runtime no longer exposes one of these routes, select the least escalated adequate Luna, Terra, or Sol route it does expose and record the deviation. Do not substitute Astra.

## Vendor and third-party profiles

Marketplace packs can ship third-party subagent `.md` profile assets under `assets/profiles/`. Codex does not consume `.md` profile files directly; map a vendor profile name through the live runtime and shared role table. A repo-local override or a vendor profile that ships a Codex adapter note takes precedence over the default mapping. See `vendor-profile-packaging.md` for the packaging contract and the consumer search-path order.

## Reviewer resources and tools

Apply shared-policy.md's reviewer capability check before dispatch. Supply the concrete reviewer inputs required by the selected profile, including the prepared diff and report destination when required, plus scope/lens, reviewed checkout/revision, and known access limits. When the child lacks the parent's catalog or the owning workflow supplies explicit review-method, resource, or proof-scratch inputs, pass the actual routes in the task brief; do not require a particular review engine. Preserve fresh context without stripping relevant skills or research. Verify actual child access rather than assuming it follows the parent or profile metadata. If needed execution/retrieval is absent, select another adequate exposed access route or provide attributed dispatcher research; otherwise record material coverage limits and request the best available review. This does not change the model/reasoning policy above.
