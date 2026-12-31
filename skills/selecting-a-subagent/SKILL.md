---
name: selecting-a-subagent
description: Use when choosing a child subagent profile, model, reasoning level, or context mode for a task.
metadata:
  source-id: selecting-a-subagent
  source-path: skills/selecting-a-subagent/SKILL.md
  provenance-name: Selecting A Subagent first-party skill
  source-category: first_party
  status: active
  owner: Harley Bartles
  use_when:
    - a `spawn_agent` or equivalent subagent call is about to be made.
    - creating or selecting a named subagent configuration.
    - recommending a child model, reasoning level, or context mode.
    - retrying failed work by changing model, reasoning, or context.
    - choosing a custom subagent profile such as `reviewer-fast`, `reviewer`, `reviewer-fixes`, `reviewer-strong`, `reviewer-security`, `reviewer-skills`, `reviewer-plans`, `reviewer-scripts`, `reviewer-simplicity`, `implementer`, or `implementer-strong`.
    - selecting an implementation, code-review, architecture-review, or adjudication agent.
  do_not_use_when:
    - to switch the current parent session when the runtime cannot change models mid-session.
    - another more specific skill owns the task.
  related_skills:
    - dispatching-parallel-agents
    - risk-gates
    - repo-worker-base
    - inspecting-the-environment
    - conducting-code-review
license: MIT
---

# Selecting a Subagent

## Bundled helper paths

Resolve a bundled helper under its owning skill directory supplied by the active runtime. In examples, `<runtime-skill-path-for-selecting-a-subagent>` means this skill's runtime location; do not assume a consumer `.agents/skills/` projection.

Use this skill before choosing a child subagent route. Detect the live dispatch contract, load the shared policy and exactly one matching environment profile, then choose the least escalated route the runtime actually exposes.

## Runtime contract

1. Detect the active child-dispatch contract.
2. Inventory exposed models, reasoning, context and capacity. For review, also check actual repository, skill/catalog, authoritative retrieval, focused execution/scratch and report-writing access; model adequacy alone does not establish capability adequacy.
3. Load `references/shared-policy.md` and exactly one matching profile.
4. Treat current runtime inventory as authoritative over stale profile metadata.
5. Choose the least escalated adequate exposed route; do not infer price or entitlement.
6. Record profile, model or inheritance, reasoning or inheritance, context mode, rationale, actual review-resource access and material limitations separately.
7. State explicitly when a desired route could not be enforced.

Routing chooses a route; it does not authorize delegation. Follow the current task, environment, and repository rules before calling a child-dispatch tool.

The workflow or stage owner decides whether delegation is warranted at all. This selector is only the second decision: if delegation is warranted, choose the least-escalated adequate profile, model, reasoning, and context mode that the live runtime exposes. Do not delegate merely because a reviewer profile exists, and do not route subagents to Astra; Astra is excluded by cost policy even when exposed.

## Profiles

| Live dispatch signature         | Profile                                    |
| ------------------------------- | ------------------------------------------ |
| `spawn_agent` with `fork_turns` (currently `collaboration.spawn_agent`) | `references/codex-spawn-agent-profile.md`  |
| Devin Desktop                   | `references/devin-desktop-profile.md`      |
| Unknown or non-Codex runtime    | `references/generic-free-first-profile.md` |

## Installing the custom profiles

The `.md` profile assets in `assets/` are Devin Desktop custom profiles. They are not used by Codex; for Codex, use the `references/codex-spawn-agent-profile.md` mapping.

If you want to use the Devin Desktop custom profiles, run the helper to install the shipped `.md` assets into the user-global Devin Desktop agents directory:

```
python3 <runtime-skill-path-for-selecting-a-subagent>/scripts/install_profiles.py --apply  # macOS/Linux
py -3 <runtime-skill-path-for-selecting-a-subagent>/scripts/install_profiles.py --apply      # Windows
```

The helper overwrites shipped profiles only when they have changed and leaves any other files in the target directory untouched. The default target is:

- macOS/Linux: `~/.config/devin/agents/`
- Windows: `%APPDATA%\devin\agents\`

Use `--target` to install to a different directory only for isolated scratch installs or other deliberate non-default targets. User-global portable installation is machine-global downstream state rather than branch-scoped state. Installing unmerged candidate profiles into the default location for dogfooding is a deliberate human choice because it affects other sessions and requires restart; do not treat it as part of branch validation. Restart the IDE before relying on changed installed profiles because profile resolution may be cached.

Do not install repo-local `<lens>.md` profiles from the pack. The consumer repo authors its own `.agents/agents/reviewer-<lens>.md` files (or omits them) for its own domain-specific surfaces. That `.agents/agents/` lane is repo-local or plugin-local custody, a consumer-owned lane distinct from user-global portable installation, and the portable installer neither stages nor installs those repo-local profiles. In particular, `reviewer-marketplace.md` is not installed by the portable installer.

## Common custom subagent profile dispatch

| Task                                                                             | Profile             |
| -------------------------------------------------------------------------------- | ------------------- |
| Cheap mechanical preflight before deeper review                                  | `reviewer-fast`     |
| Most review tasks, focused re-reviews, and architecture challenges               | `reviewer`          |
| Full branch/PR diff review where the whole branch is in scope                    | `reviewer-strong`   |
| Secrets and PII exposure lens in a full-branch/PR diff                                   | `reviewer-security` |
| `SKILL.md`/reference/prompt-robustness lens                                      | `reviewer-skills`   |
| Plans, specs, or roadmap changes at the repository's declared locations          | `reviewer-plans`    |
| Script safety, CLI compliance, shebangs, or `--check`/`--apply` classification   | `reviewer-scripts`  |
| Advisory simplicity, necessity, dead-code, and scope-control lens                | `reviewer-simplicity` |
| Small, tightly focused reviews or coherent single-responsibility re-review diffs | `reviewer-fixes`    |
| Repo-specific lens for surfaces not covered by the portable set                  | `.agents/agents/reviewer-<lens>.md` (see below) |
| Bounded implementation / bugfix                                                  | `implementer`       |
| Implementation that needs more reasoning or broader context                      | `implementer-strong` |

The dispatcher supplies the concrete inputs required by the selected profile, plus scope/context and the reviewed checkout or revision. For reviewers, input requiredness is mode- and delivery-aware: branch review requires a prepared `<diff_path>`; scoped fix re-review uses `<fix_diff_path>` rather than `<diff_path>`; and plan/spec isolation may omit `<diff_path>` where `reviewer-plans` defines that mode. When file-report delivery is required, include `<log_path>` or the workflow-owned report destination. If the workflow explicitly replaces file-report delivery, follow that delivery contract instead of inventing a log path. When the owning workflow uses explicit review-method, catalog, resource, proof-scratch, or capability inputs, pass the actual routes and limits in the task brief; do not require a particular review engine. Supply a catalog if a fresh child does not receive one. A globally installed Devin profile cannot resolve a skill through an assumed relative path. The reviewer does not recreate missing packages; unavailable research or execution yields a truthful best-available review and explicit gaps. Use the [shared policy](references/shared-policy.md) for capability recovery.

For maintainer and orchestrator contract details, read [portable-profile-contract.md](references/portable-profile-contract.md) before changing reviewer inputs, terminal grammar, coverage reporting, or continuation behavior. It is guidance, not a runtime include. Partial terminal forms are part of the general portable reviewer contract, not only budgeted whole-branch reviews. Focused lens clean verdicts are scoped to the assigned lens scope and are not whole-branch evidence. Automatic wall-clock budgeting remains limited to `reviewer-strong` whole-branch review and `reviewer` with `review_scope=whole-branch`; those routes use `time_budget_minutes` (default 10 minutes when omitted), and whole-branch dispatch workflows state the chosen budget explicitly even when it is 10. The `<prior_review_report_path>` / `<continuation_scope>` continuation mechanism remains limited in this slice to `reviewer` and `reviewer-strong`, and only to whole-branch continuation dispatches. For `reviewer`, continuation inputs with an omitted or `focused` `<review_scope>` are contradictory mode inputs and must block rather than consume the continuation seat. `<prior_review_report_path>` and `<continuation_scope>` are required together, a fresh `<time_budget_minutes>` is required, and the default cap is one scoped continuation; continuation-of-continuation is outside that cap. The continuation reviewer must read the prior report before applying the continuation scope. Do not invent unsupported continuation inputs for focused lenses, `reviewer-fast`, or `reviewer-fixes`. A focused-lens partial result is incomplete assigned-scope evidence: re-dispatch only under the owning workflow's normal rules, accept documented residual coverage risk, or escalate. Slice 3 measurement, not Slice 2, decides any role-scaled timeboxes or generation machinery. Routing guidance chooses a profile and inputs; it does not authorize delegation.

## Lens dispatch from `## Applies to`

Every specialist lens profile in the Devin Desktop agents search path (portable or repo-local) should include a `## Applies to` section with:

- `inputs:` - required and optional dispatch placeholders. Common package, description, resource and report inputs are parameter requirements, not lens applicability triggers.
- `globs:` - changed-path cues for discovering candidate lenses.
- `keywords:` - subject cues for discovering candidate lenses.

When selecting one or more lenses for a PR or a branch diff, read the relevant profile files and match them in this order:

1. Establish the requested review role and scope. A supplied domain artifact can warrant its lens when that artifact is being reviewed or governs the change, such as `<plan_path>` for plan compliance. Merely supplying `<diff_path>`, `<pr_description>`, resource entrypoints or report paths does not select any specialist.
2. Use changed-file globs and subject keywords to discover candidate lenses, then verify relevance against the changed behavior and each lens's remit. A broad glob or incidental word alone does not justify an unrelated specialist seat. Honor an explicit human or repository requirement for a lens.
3. Assess relevant trust boundaries even without keyword matches. Use reviewer-security for committed secrets, credentials, real identifiers, or privacy/PII exposure. Treat behavioral authentication/authorization, untrusted input/output, process/filesystem, serialization, and dependency risks as part of the adequate general or whole-branch review route rather than the secrets/PII lens. If no specialist applies, select the adequate whole-branch route.

`reviewer-simplicity` is advisory and intentionally broad-globbed. Do not dispatch it for every diff merely because `**/*` matches; use it when necessity, dead code, excessive abstraction, or scope control is a meaningful review question, or when a human or repository policy explicitly requests it.

Prefer the least escalated lens that covers the diff. For broad, multi-surface branches, include all matching lenses rather than a single generalist.

## Repo-specific lens profiles

A consumer repo can extend the portable lens set by authoring a hand-edited `.agents/agents/reviewer-<lens>.md` override. These are not installed by the marketplace; they are repo-local and should use lens names distinct from the portable vendor profiles.

Use this when the repo has domain-specific surfaces that a generic lens cannot cover. For example, one consumer might add a `.agents/agents/reviewer-marketplace.md` lens for pack generation, another might add `reviewer-domains.md` for domain canon, or `reviewer-tests.md` for a test harness. These are not part of the portable pack.

When the owning review workflow authorizes lens dispatch, discover applicable reviewer profiles from the active runtime and repository routes, assess their Applies-to cues against the diff and its trust boundaries, and select only the warranted lenses. When the Superpowers+ workflow owns the review, use requesting-code-review for whole-branch review and conducting-code-review for the reviewer method; otherwise use the consumer workflow's equivalent review method. Profile availability does not authorize additional dispatches.

## Vendor and third-party profiles

This skill source-custodies first-party portable subagent `.md` profiles under `assets/`; generated plugin output mirrors them. Run `python3 <runtime-skill-path-for-selecting-a-subagent>/scripts/install_profiles.py --apply` on macOS/Linux or `py -3 <runtime-skill-path-for-selecting-a-subagent>/scripts/install_profiles.py --apply` on Windows to copy the runtime copies to the Devin Desktop user-global agents directory (`~/.config/devin/agents/` or `%APPDATA%\devin\agents\` on Windows). Use `--target <dir>` to install elsewhere; the default target is the canonical surface for shared, portable profiles.

When choosing a profile, inspect the Devin Desktop agents locations:

1. Built-in profiles documented in `references/devin-desktop-profile.md`.
2. User-global profiles (`~/.config/devin/agents/` or `%APPDATA%\devin\agents\` on Windows).
3. `.devin/agents/<name>.md` user- or repo-local hand-authored overrides.
4. `.agents/agents/<name>.md` plugin-local or vendor profiles.

Exact same-name collision resolution is runtime-owned and may change; do not rely on shadowing for portable behavior. `.devin/agents/` is user-managed override custody and is not created or modified by the installer. No skill should create or pressure the consumer to create `.devin/agents/`. `.agents/agents/` remains available for plugin-local or vendor profiles staged by other marketplace tooling; third-party vendor profiles under pack `assets/profiles/` are a separate deployment lane.

See `references/vendor-profile-packaging.md` for the packaging contract and the full consumer search-path order.

## Common pressure

When the obvious choice is unclear or contested, read `references/pressure-scenarios.md` first.
