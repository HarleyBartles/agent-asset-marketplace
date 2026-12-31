### Devin Desktop dispatch contract

The only caller-controllable subagent control in Devin Desktop is the `run_subagent` dispatch `profile`. Devin custom profiles may pin a model in their own frontmatter, but the caller does not supply a model, reasoning effort, context tier, or paid route at dispatch. Do not attempt to specify those in the `task` prompt or elsewhere.

`run_subagent` accepts:

- `profile`: `subagent_explore` (read-only), `subagent_general` (full tool access), or a custom profile exposed through the Devin agents search path
- `task`: the instruction
- `title`: short human-readable label
- `is_background`: launch in the background for parallel work
- `resume`: continue a previous subagent

For the built-in generic profiles, the runtime assigns the same model as the parent session. Custom profiles may declare `model:` in their `.md` frontmatter; the live profile resolution is authoritative. Do not encode current model names or versions in prompts, task briefs, or rationale; they may change.

### Selecting the dispatch profile

- `subagent_explore` — read-only exploration, research, inventories, scans, technical review, code review, and any task that does not require file edits or command execution.
- `subagent_general` — implementation, mutation, file edits, command execution, validation, and any task that requires write or exec access.

A task needing command execution or report/scratch writes is normally subagent_general with bounded actions. Use subagent_explore for review only when its actual reading/research surface suffices; focused proofs can require general access while reviewed code remains protected.

Use the generic routing table only when no more specific custom profile is available or applicable. When the custom profiles below are available, their task-specific rows take precedence over these fallback routes.

### Task routing

| Task                                                   | Dispatch                                                                                  |
| ------------------------------------------------------ | ----------------------------------------------------------------------------------------- |
| Live source exploration / planning (read-only)         | `subagent_explore`                                                                        |
| Planning that will be implemented by the same subagent | `subagent_general`                                                                        |
| Mechanical / approved implementation                   | `subagent_general`                                                                        |
| Hidden root-cause bug                                  | `subagent_general` with broad investigation and bounded mutation                          |
| Screenshot / frontend diagnosis                        | `subagent_general` if interactive tooling is needed, else `subagent_explore`              |
| Technical code review                                  | Fresh context; `subagent_explore` only when its actual access suffices, otherwise `subagent_general` with bounded review actions |
| Architecture / intent challenge                        | `subagent_explore` with a focused, non-overlapping prompt                                 |
| Large repo / diff context pressure                     | Decompose across `subagent_explore` and `subagent_general`; there is no paid context tier |
| Retry after a failed subagent                          | Refine the prompt, narrow scope, or decompose; do not retry by "changing model"           |

### Deviation from shared policy

The shared policy's free/included/metered and cost-preference rules do not apply in Devin Desktop because the runtime does not expose paid or metered choices. Route by capability and access need only.

### Custom subagent profiles (Devin Desktop only)

The `.md` profile assets under `assets/` are Devin Desktop custom profiles. They are not used by Codex; for Codex, use `references/codex-spawn-agent-profile.md`.

Devin Desktop searches `~/.config/devin/agents/` (or `%APPDATA%\devin\agents\` on Windows) for user-global profiles, `.devin/agents/` for user/repo-local hand-authored overrides, and `.agents/agents/` for plugin-local profiles installed by marketplace packs. Exact same-name collision resolution is runtime-owned and may change; portable guidance should use unique names rather than rely on shadowing. Each profile is a named `.md` file: `reviewer.md`, `reviewer-fixes.md`, `reviewer-strong.md`, `implementer.md`, `implementer-strong.md`, etc. A skill can dispatch to a custom profile using the `profile:` argument to `run_subagent`.

The `selecting-a-subagent` helper installs shipped first-party portable profiles to the user-global Devin Desktop agents directory by default. That user-global lane is machine-global downstream state rather than branch-scoped state; use `--target` only for isolated scratch installs or another deliberate non-default target. Restart the IDE before relying on changed installed profiles because profile resolution may be cached. Installing unmerged candidate profiles for dogfooding is a deliberate human choice because it affects other sessions and requires restart.

The custody lanes are distinct: `.devin/agents/` is user-managed override custody and is not created or modified by the installer; `.agents/agents/reviewer-<lens>.md` is repo-local or plugin-local custody, a consumer-owned lane distinct from user-global portable installation, and the portable installer neither stages nor installs those repo-local profiles. For example, `reviewer-marketplace.md` is not installed by the portable installer. Third-party vendor profiles under pack `assets/profiles/` are a separate deployment lane.

| Task                                                                             | Dispatch                                    |
| -------------------------------------------------------------------------------- | ------------------------------------------- |
| Cheap mechanical preflight before deeper review                                  | `run_subagent profile: reviewer-fast`       |
| Most reviews, architecture challenges, and focused re-reviews                    | `run_subagent profile: reviewer`            |
| Full branch/PR diff review where the whole branch is in scope                    | `run_subagent profile: reviewer-strong`     |
| Secrets and PII exposure lens                                                   | `run_subagent profile: reviewer-security`   |
| `SKILL.md`, reference, and prompt-robustness lens                                | `run_subagent profile: reviewer-skills`     |
| Plan, spec, or roadmap lens                                                      | `run_subagent profile: reviewer-plans`      |
| Script and CLI tooling lens                                                      | `run_subagent profile: reviewer-scripts`    |
| Advisory simplicity, necessity, dead-code, and scope-control lens                | `run_subagent profile: reviewer-simplicity` |
| Small, tightly focused reviews or coherent single-responsibility re-review diffs | `run_subagent profile: reviewer-fixes`      |
| Bounded implementation / bugfix                                                  | `run_subagent profile: implementer`         |
| Implementation that needs more reasoning or broader context                      | `run_subagent profile: implementer-strong`  |

Reviewer dispatches must pass the prepared inputs for the selected mode in the task; the reviewer subagent does not resolve diffs itself. Branch review requires a prepared `<diff_path>`; scoped fix re-review uses `<fix_diff_path>` rather than `<diff_path>`; and plan/spec isolation may omit `<diff_path>` where `reviewer-plans` defines that mode. `<pr_description>` remains optional unless a role says otherwise. When file-report delivery is required, include `<log_path>` or the workflow-owned report destination; if the workflow explicitly replaces file-report delivery, follow that delivery contract instead.

| Task                        | Dispatch           |
| --------------------------- | ------------------ |
| Broad read-only exploration | `subagent_explore` |
| Broad mixed work            | `subagent_general` |

Custom profiles may declare `model:` in their `.md` profile file. The runtime honors that model when the subagent is launched, but the tool set is also constrained by the profile `name` and is cached; edits may not take effect until the IDE is restarted. Inspect the active profile file for its pin rather than repeating model names in dispatch rationale. Shipped profiles intentionally omit `allowed-tools` so the runtime can provide the write and execution access needed for scratch reports and verification; do not add a restrictive `allowed-tools` list unless the profile is meant to narrow access. When a profile requires `write` for reports, missing write access is a capability limit; do not use `exec` to bypass that profile contract.

### Vendor and third-party profiles

Marketplace packs can ship third-party subagent `.md` profile assets under `assets/profiles/`. First-party portable profiles are source-custodied in the `selecting-a-subagent` skill `assets/` directory, mirrored into generated plugin output, and installed to the user-global agents directory by `install_profiles.py --apply`.

`.devin/agents/` is the user-managed hand-authored override location, but the installer does not create, modify, or remove `.devin/agents/`. Because same-name collision resolution is runtime-owned and may change, portable guidance should use unique names rather than rely on shadowing. Plugin-local profiles staged in `.agents/agents/` by other marketplace tooling are also considered. See `vendor-profile-packaging.md` for the packaging contract and the full consumer search-path order.

### What not to do

- Do not specify a model name, version, reasoning level, context tier, or paid route. The tool has no such parameters.
- Do not select `subagent_general` for review merely because it is broader; use it only when focused execution or report/scratch writes require that actual tool surface, and bound actions to review rather than implementation.
- Do not select `subagent_explore` for tasks that must write files or run commands.
- Do not treat `is_background` as a model or reasoning selector; it only controls parallel launch.
- Do not request paid context; no such option exists.

## Reviewer resources and tools

Apply shared-policy.md's reviewer capability check before dispatch. Supply the concrete reviewer inputs required by the selected profile, including the prepared diff and report destination when required, plus scope/lens, reviewed checkout/revision, and known access limits. When the child lacks the parent's catalog or the owning workflow supplies explicit review-method, resource, or proof-scratch inputs, pass the actual routes in the task brief; do not require a particular review engine. Preserve fresh context without stripping relevant skills or research. Verify actual child access rather than assuming it follows the parent or profile metadata. If needed execution/retrieval is absent, select another adequate exposed access route or provide attributed dispatcher research; otherwise record material coverage limits and request the best available review. This does not change the model/reasoning policy above.
