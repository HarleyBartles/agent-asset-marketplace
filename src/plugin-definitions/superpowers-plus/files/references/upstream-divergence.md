# Superpowers+ upstream divergence

This is the living record of how Superpowers+ intentionally differs from upstream `obra/superpowers`.

Use it when rebasing onto a new upstream release, reviewing an upstream pull request for relevance, or changing behavior that touches an upstream-derived skill. It is written for agents and maintainers. It is not a user manual and it is not executable workflow guidance.

## Current basis

- Upstream repository: <https://github.com/obra/superpowers>
- Active upstream basis: v7.1.0 at commit `522986dabe61efd8bee711a6ffe30df679cf6195`
- Audited prior comparison point: v6.4.1 at commit `5bf4e78011075bcfc0dc295f0724994cd123ee71`
- Superpowers+ plugin version: `7.1.0`
- Upstream source is not vendored. The pinned upstream repository is the comparison source.
- Canonical editable copy of this file: `src/plugin-definitions/superpowers-plus/files/references/upstream-divergence.md`
- Generated install copy: `dist/plugins/superpowers-plus/references/upstream-divergence.md`

Paths in this document are relative to the marketplace repository root unless stated otherwise.

## Maintenance contract

This document is current truth, not a changelog. Update it in the same change that:

- moves the active upstream basis;
- intentionally changes behavior in an upstream-derived skill;
- adds, retires, or reclassifies a Superpowers+ skill;
- changes a plugin-level execution, custody, review, authority, or publication rule;
- discovers that a previously accidental difference is now intentional.

Do not use this file to record every textual diff. Frontmatter, provenance, path rewrites, and namespace rewrites are mechanical differences. Record semantic intent: what behavior is retained, replaced, added, or deliberately not adopted.

The skill files remain the operative behavior. This document explains why they differ and how to treat those differences during a rebase. If this document and a skill disagree, treat that as a defect: either fix the skill or update this record in the same correction.

## Disposition vocabulary

Use these classifications in rebase notes and review discussion:

| Disposition | Meaning |
|---|---|
| `aligned` | Upstream behavior is retained closely. Merge upstream corrections here unless Superpowers+ has a documented reason not to. |
| `adapted` | The upstream core is retained, but Superpowers+ deliberately changes part of the behavior. Rebase by merging upstream intent, not by overwriting the file. |
| `plus-only` | Superpowers+ adds a surface with no upstream counterpart. Upstream changes cannot remove it directly, but upstream changes may make it redundant. |
| `replaced` | An upstream behavior is deliberately not adopted. Do not restore it merely because upstream still has it. |
| `retired` | A former Superpowers+ or upstream-influenced surface was removed intentionally. Do not reintroduce it without a new decision. |
| `watch` | A specific seam needs judgment during the next rebase. |

## Rebase procedure

When a new upstream release is being evaluated:

1. Pin the exact upstream release commit in scratch or the comparison checkout. Do not compare against a moving branch tip.
2. Diff upstream between the current active basis and the candidate basis.
3. For each upstream change, classify it as adopt, adapt, defer, or reject.
4. Read the skill's row and detailed notes here before treating a local difference as a merge conflict. Many differences are intentional behavior, not stale copies.
5. Merge upstream corrections into aligned sections even inside adapted skills. Preserve documented plus behavior while doing so.
6. Reassess `plus-only` skills whenever upstream adds overlapping functionality. Retire or narrow them when upstream owns the behavior better.
7. Update `SOURCE.md`, this document, skill provenance pins, plugin metadata, and generated `dist/` output in the same execution path.
8. Run the owning skill tests, pressure assets, marketplace regeneration, and repository validation. Treat missing validation as incomplete rebase evidence.

A good rebase commit should make intentional differences easier to recognize, not hide them inside a large mechanical overwrite.

## Cross-cutting divergences

These apply across most or all upstream-derived skills.

### Marketplace custody metadata

Every upstream-derived skill carries marketplace frontmatter, provenance metadata, ownership, lifecycle status, structured use conditions, related-skill routing, license data, `agents/openai.yaml`, and a `## Provenance` section naming the upstream basis. Upstream uses minimal frontmatter and has no marketplace custody model.

Rebase posture: mechanical. Reapply the marketplace header and provenance shape after importing upstream body changes.

### Namespacing and runtime invocation

Superpowers+ removes upstream `superpowers:` namespaces because plugin installation already namespaces skills. It renames the bootstrap skill to `using-superpowers-plus` and rewrites upstream `../using-superpowers/references/` links accordingly.

Helper invocations use `<runtime-skill-path-for-...>` placeholders rather than assuming consumer `.agents/skills/` paths. Windows Bash execution assumes Git Bash. The Python-backed custody entrypoint uses the small plus-only `resolve-runtime` helper to select `PYTHON_EXECUTABLE`, `python3`, `python`, or the Windows `py -3` launcher as the invoking Bash sees them.

Rebase posture: mechanical plus runtime-sensitive. Do not restore upstream relative helper calls without checking Windows and installed-plugin path behavior.

### Script shape and portable implementation

Superpowers+ preserves upstream's no-extension SDD script names and invocation shape where those names are part of the upstream interface: `sdd-repo`, `sdd-workspace`, `task-brief`, `review-package`, `task-start`, and `task-done`. `sdd-repo` is upstream verbatim. `task-brief` and `review-package` retain upstream Bash implementations, including upstream's cached-deleted-plan handling and extraction-safe `${BASH:-bash}` invocation, with only their workspace-path comments adjusted for Superpowers+ custody. `task-start` and `task-done` are upstream implementations plus the intentional `-C DIR` extension and the script-directory resolution that extension requires. `sdd-workspace` is the deliberate implementation seam: it preserves upstream's CLI and `-C` behavior while delegating plus-only off-repo custody resolution to `subagent-workspace/scripts/workspace.py`. `resolve-runtime` is plus-only but follows upstream script conventions; it only selects a Python 3 interpreter and does not probe or reconcile host environments because Git Bash is the supported Windows Bash host.

This is intentionally different at the custody seam, not across the whole script surface. Upstream Bash continues to own task extraction and review-package construction so future upstream fixes merge directly. Python remains the portable owner for the plus-only off-repo workspace custody contract and for direct `subagent-workspace` helper use. `task-start` and `task-done` retain the Superpowers+ `-C DIR` convenience even though upstream's executing scripts do not expose it.

Rebase posture: adapted. Take upstream scripts verbatim when behavior is aligned. When behavior intentionally diverges, patch the upstream script rather than writing a parallel wrapper. Plus-only scripts follow upstream script conventions. Port upstream behavioral fixes into the direct Python helpers only when helper parity matters. Do not add shell pass-through wrappers for first-party Python tools unless shell-specific behavior or an upstream contract justifies them.

### Supported runtime scope

Upstream is written as a broader multi-harness system. Superpowers+ currently targets the marketplace's supported Codex and Devin Desktop routes. Harness references that are not maintained here are omitted or narrowed.

Rebase posture: adapted. Import upstream harness corrections only when they affect supported runtimes or portable behavior.

### Off-repo worktree and scratch custody

Upstream places plan execution state in an in-repository, git-ignored `.superpowers/sdd/` workspace. Superpowers+ deliberately uses sibling custody:

- worktrees: `../_agent-worktrees/<repo-name>/<branch>`
- scratch: `../_agent-scratch/<repo-name>/<branch>/<plan-or-task>`

This protects repository cleanliness, survives `git clean`, keeps generated or transient evidence out of source custody, and gives worktrees stable identity. The SDD entrypoints retain upstream invocation shape and resolve artifacts through `sdd-workspace`, whose implementation delegates this custody contract to `skills/subagent-workspace/scripts/workspace.py`.

Rebase posture: replaced. Do not restore in-repo `.superpowers/sdd/` as the normal workspace. The mention of `.superpowers/sdd/progress.md` in `skills/subagent-driven-development/references/resuming.md` is a legacy-workspace warning retained with upstream text, not a current path contract.

### Repository-declared homes

Upstream uses fixed `docs/superpowers/` locations for specifications and plans. Superpowers+ requires repository-declared homes and uses `.agents/specs/` or `.agents/plans/` only when the repository adopts those conventions or declares no other home.

Rebase posture: replaced. Preserve repository-declared custody and artifact lifecycle integration.

### Human-owned authority boundaries

Superpowers+ strengthens stops for product, canon, privacy, licensing, destructive, and other authority decisions. A technically reproducible failure or a well-formed plan does not authorize new semantics, changed requirements, or irreversible action.

Rebase posture: intentional strengthening. Merge upstream safety improvements, but do not weaken these stops to match upstream wording.

### Execution-lane authority

Upstream asks the human to choose an execution method, but does not define a durable authority order for later mismatch. Superpowers+ records the lane in the plan's `Execution Strategy` field and gives this order:

1. explicit human direction;
2. the human-approved plan lane;
3. the executor's assessment when no lane is settled.

The active lane should not switch mid-run unless the human asks.

Rebase posture: plus-only behavior layered onto upstream handoff. Preserve `references/execution-lane-override.md` and the `Execution Strategy` plan field.

### Subagent routing and review resources

Upstream speaks in general model tiers and generic subagent dispatch. Superpowers+ routes implementer, reviewer, and re-reviewer selection through `selecting-a-subagent`, which owns concrete runtime profiles, reasoning or context modes, lens applicability, and resource-access constraints.

Review dispatch additionally supplies a `conducting-code-review` entrypoint, resource discovery routes, repository and revision facts, capability limits, proof scratch, and the report destination.

Superpowers+ also intentionally adds prompt-level timeboxes for whole-branch review, explicit partial coverage reporting, and at most one scoped continuation pass across `requesting-code-review`, `subagent-driven-development`, and `executing-plans`. This bounds one review pass without weakening independent review or turning partial evidence into a clean complete review.

Rebase posture: plus-only routing and review-coverage behavior layered onto upstream orchestration. Do not replace it with a hardcoded generic subagent or model tier, and do not drop timeboxed partial-coverage truth merely because upstream has no equivalent mechanism.

### Validation, evidence, and publication proof

Superpowers+ uses state-bound evidence, declared repository gates, source-versus-generated validation, exact remote-head proof, PR proof, and post-merge branch-retirement proof. Local success is not completion.

Rebase posture: intentional strengthening. Merge upstream validation improvements, but preserve the marketplace proof model.

### Test and pressure collateral

Superpowers+ ships skill tests, pressure prompts, scenario collateral, Python helper tests, and runtime-routing tests that upstream does not ship. These assets encode intentional behavior and should be consulted before changing it.

Rebase posture: plus-only. Update the tests when intentional behavior changes; do not treat their absence upstream as a reason to delete them.

## Skill inventory

| Skill | Disposition | Summary |
|---|---|---|
| `using-superpowers-plus` | `adapted` | Replaces upstream first-turn bootstrap with a proportionate router, explicit fast paths, bounded repository discovery, and supported-runtime routing. |
| `brainstorming` | `adapted` | Retains the upstream v7.1 conversation and builder-check core while adding repository design custody, roadmap escalation, and human-owned decision stops. |
| `writing-plans` | `adapted` | Retains the upstream proportionality and plan-quality core while adding repository planning custody, artifact lifecycle rules, and durable execution-lane selection. |
| `writing-roadmaps` | `plus-only` | Adds epic sequencing, just-in-time plans, externally blocked scope handling, and roadmap custody. |
| `asking-clarifying-questions` | `plus-only` | Adds a narrow mid-flight clarification route, especially for one missing fact or human-owned taste ambiguity. |
| `executing-plans` | `adapted` | Retains the upstream execution spine and script implementation shape while replacing workspace custody, implementation baseline, and closeout proof. |
| `subagent-driven-development` | `adapted` | Retains the upstream controller model, reference decomposition, and script implementations while adding concrete runtime routing, expanded authority stops, off-repo workspace custody, and richer review inputs. |
| `subagent-workspace` | `plus-only` | Owns the Python off-repo scratch custody implementation behind `sdd-workspace` and the direct portable helper contract. |
| `selecting-a-subagent` | `plus-only` | Owns runtime-specific profile, model, reasoning, context, lens, and resource-access routing. |
| `dispatching-parallel-agents` | `adapted` | Retains the upstream parallel-dispatch core and adds execution-lane authority integration. |
| `requesting-code-review` | `adapted` | Retains the upstream request shape while adding review baselines, runtime reviewer routing, prepared branch or PR diff packages, and reviewer resource contracts. |
| `receiving-code-review` | `adapted` | Retains most upstream behavior and adds verification of the review basis and reviewer capability limits. |
| `conducting-code-review` | `plus-only` | Adds the reviewer-side workflow for resource discovery, scoped proof, lens routing, verdict support, and review-basis reporting. |
| `publishing-source` | `plus-only` | Adds publication decision-making and exact publication proof. |
| `finishing-a-development-branch` | `adapted` | Retains upstream branch-completion and never-committed-file protections while adding state-bound validation, exact-head post-merge proof, canonical worktree retirement, and scoped session runtime-resource closeout. |
| `using-git-worktrees` | `adapted` | Retains upstream environment detection and base protections while making canonical sibling worktree custody supersede native-tool convenience. |
| `inspecting-the-environment` | `plus-only` | Adds bounded pre-action environment, shell, path, connector, capability, and mutation-authority discovery. |
| `systematic-debugging` | `aligned` | Retains the upstream four-phase method closely, with small authority, Windows, and test-collateral additions. |
| `test-driven-development` | `adapted` | Retains the upstream TDD core while narrowing test obligation to independent behavior and requiring the declared complete gate. |
| `verification-before-completion` | `adapted` | Replaces unconditional fresh-per-message proof with state-bound evidence reuse when the tested state is unchanged. |
| `writing-skills` | `adapted` | Retains upstream authoring and evaluation guidance while adding marketplace custody, provenance lanes, scaffolding, and validation tooling. |
| `diagnosing-superpowers` | `adapted` | Retains upstream analytical prompts and safety hardening while narrowing harness scope, workspace custody, delegation authority, session discovery, and connector-safe evidence handling. |

## Detailed rebase notes

### `using-superpowers-plus`

Retained from upstream: subagent-stop rule, skill-first routing concept, announce convention, priority model, and red-flag rationalization table.

Intentional differences:

- replaces the upstream coercive one-percent bootstrap framing with a proportionate sole first-turn router;
- adds tiny reversible fast path, taste-ambiguity stop, checkpoint-first resume exception, destructive-authority stop, and repository-guidance conflict handling;
- routes directly to `writing-plans` when an approved spec already exists;
- adds bounded bootstrap ordering through `references/bootstrap-routing.md` and `references/repo-doctrine.md`;
- uses `inspecting-the-environment` only for route-changing facts;
- narrows platform adaptation to maintained runtimes and routes model or profile choice through `selecting-a-subagent`.

Watch: upstream changes to the core skill-routing rule and red flags remain relevant. Do not re-import unconditional escalation language without an explicit proportionality decision.

### `brainstorming`

Retained from upstream: the v7.1 conversation model, first-message behavior, visual companion, written-design expectations, builder check, and approval gate.

Intentional differences:

- reads `references/design-baseline.md` before repository-backed design work;
- uses repository-declared specification homes rather than fixed `docs/superpowers/specs/` paths;
- escalates project-sized software work to `writing-roadmaps` instead of merely sequencing separate brainstorms;
- adds a hard stop for consequential human-owned product, canon, privacy, licensing, or authority decisions;
- removes the retired planning-handoff review and numeric gate behavior.

Watch: merge upstream changes to the conversation, builder check, and visual companion. Preserve repository custody and human-authority stops.

### `writing-plans`

Retained from upstream: proportionality model, scope check, right-sizing, step granularity, exact interface expectations, plan template, Review Focus, self-review, and execution-lane choice.

Intentional differences:

- reads `references/planning-baseline.md` before repository-backed planning;
- uses repository-declared in-flight plan homes rather than fixed `docs/superpowers/plans/` paths;
- requires the saved plan to be committed before handoff;
- excludes human-owned post-handoff actions from implementation checklists;
- adds the `Execution Strategy` field and records the chosen lane with a concise reason;
- includes `dispatching-parallel-agents` as a possible lane for genuinely independent tracks;
- uses `references/plan-scope-sizing.md` for oversized-plan decisions.

Watch: upstream plan-quality improvements should normally merge. Do not replace plan-specific lane judgment with plan length or numeric scoring.

### `writing-roadmaps`

Plus-only. It operationalizes large-goal sequencing through start, continue, and split lanes; just-in-time planning; roadmap status; externally blocked scope separation; and live look-ahead updates.

Watch: if upstream adds a roadmap mechanism, compare it against this skill before keeping both. Preserve the external-blocker distinction unless upstream owns it explicitly.

### `asking-clarifying-questions`

Plus-only. It owns narrow mid-flight ambiguity after safe internal resolution fails. It asks one focused question, gives a recommendation when possible, records the answer, and continues. Large design questions still belong to `brainstorming`; authority and safety questions still belong to their owning gates.

Watch: upstream brainstorming improvements do not make this redundant because this skill covers execution-time ambiguity rather than initial design discovery.

### `executing-plans`

Retained from upstream: branch-before-edit discipline, task loop, completion contract, ledger behavior, final review, closing-section handling, and rationalization resistance.

Intentional differences:

- reads `references/implementation-baseline.md` before repository-backed implementation;
- uses upstream task extraction and review-package Bash implementations while resolving artifacts through off-repo scratch rather than in-repo `.superpowers/sdd/` state;
- keeps `task-start` and `task-done` as upstream scripts plus the intentional `-C DIR` extension;
- requires exact workspace-path verification before cleanup;
- integrates execution-lane override rules.

Watch: merge upstream execution-flow corrections directly. Preserve the off-repo custody implementation unless a future upstream mechanism satisfies the same custody contract.

### `subagent-driven-development`

Retained from upstream: controller model, preflight and batching references, branch guard, task loop, report handling, task review, fix loop, final review, deferred minors, rulings, and most reference decomposition.

Intentional differences:

- invokes `selecting-a-subagent` before implementer, reviewer, and re-reviewer dispatch;
- expands stop conditions for unauthorized destructive work, security-sensitive action, outside-worktree side effects, and human-owned requirement or authority decisions;
- preserves upstream Bash implementations for repository detection, task extraction, and review-package construction, while `sdd-workspace` delegates plus-only custody resolution to `subagent-workspace`;
- enriches reviewer inputs with the review entrypoint, resource discovery routes, revision facts, capability limits, proof scratch, and report destination;
- requires human decision when resolving a review conflict would change an approved requirement or authority boundary;
- integrates execution-lane override rules.

Watch: upstream reference decomposition remains aligned and should merge. The stop list, routing layer, workspace custody, and reviewer contract are deliberate divergence.

### `subagent-workspace`

Plus-only. It owns off-repo scratch resolution, plan identity, direct brief generation, direct review-package generation, UTF-8 output, `--check` and `--apply` behavior, and Windows-safe Python implementation. The upstream-shaped `sdd-workspace` entrypoint delegates custody resolution here. It also supports planless branch or PR review packages.

Watch: upstream changes to workspace semantics should be evaluated as requirements, not copied as implementation. The custody contract is the intentional difference.

### `selecting-a-subagent`

Plus-only. It detects the live runtime dispatch signature and selects the least escalated adequate profile, model, reasoning, and context route. It also owns portable reviewer and implementer lens assets, installation helpers, and repo-local override discovery. The portable set includes focused lenses such as security, skills, plans, scripts, and advisory simplicity; Devin uses the `.md` profiles and Codex maps the same semantic roles to live exposed models at dispatch.

Portable profile bodies are workflow-neutral: they may consume supplied review evidence but must not require a particular review engine, metrics schema, or generated ledger. The security lens is deliberately limited to secrets, credentials, real identifiers, and privacy exposure; behavioral security remains part of the adequate general or whole-branch review. Marketplace-specific checklist details belong in consumer or repo-local lens profiles rather than the portable assets.

Watch: upstream model-tier prose does not replace this skill. Reassess only if upstream becomes runtime-concrete in a way compatible with Devin Desktop and Codex.

### `dispatching-parallel-agents`

Retained from upstream: independent-domain identification, focused task decomposition, parallel dispatch, integration review, prompt structure, and misuse warnings.

Intentional differences: adds execution-lane authority integration when invoked from a plan.

Watch: this is otherwise close to upstream. Merge upstream corrections directly, preserving the lane note.

### `requesting-code-review`

Retained from upstream: review trigger boundaries, SHA capture, reviewer-prompt core, severity handling, and rationalization resistance.

Intentional differences:

- reads `references/code-review-baseline.md` before review;
- routes reviewer selection through `selecting-a-subagent` rather than hardcoding a generic subagent;
- supplies review resources, capability limits, proof scratch, and report destination;
- adds prepared branch or PR diff packages through the review-package helper;
- adds reviewer output for unrelated existing observations and review basis;
- permits focused reviewer proof in owned scratch while protecting reviewed source, HEAD, index, and branch.

Watch: upstream reviewer-prompt improvements remain relevant. Do not restore the strict read-only rule in a way that prevents disclosed, bounded proof in owned scratch.

### `receiving-code-review`

Retained from upstream: response pattern, verification before implementation, pushback rules, source-specific handling, implementation order, examples, and GitHub thread behavior.

Intentional differences: adds verification of the review basis, reviewer capability limits, missing-access re-dispatch or attributed research, separation of unrelated existing observations, and scoped fix re-review.

Watch: this is close to upstream. Preserve the review-basis addition while merging upstream changes.

### `conducting-code-review`

Plus-only. It is the reviewer-side counterpart to `requesting-code-review`: resource discovery, authoritative research, proportionate proof, mutation boundaries, lens applicability, verdict support, unrelated-observation separation, and concise review-basis reporting.

Watch: upstream does not currently own this reviewer-side contract. Do not drop it when importing upstream request-side changes.

### `publishing-source`

Plus-only. It owns whether completed source should be committed, pushed, exposed through a PR, tagged, released, or exported, and requires exact publication proof rather than local success.

Watch: upstream branch-finishing behavior overlaps mechanically but does not own marketplace publication proof.

### `finishing-a-development-branch`

Retained from upstream: integration menu, local-merge flow, PR flow, discard authority, never-committed-file protection, scratch survivor checks, and file-disposition menu.

Intentional differences:

- verifies state-bound validation evidence rather than blindly re-running stale proof;
- adds post-merge re-entry for externally merged PRs;
- requires exact recorded branch-head equality before retirement;
- distinguishes squash-merge non-ancestry from unretired additional work;
- uses `remove_worktree.py` and repository cleanup capabilities instead of path-heuristic removal;
- separates scoped session runtime-resource closeout from worktree deletion, so a retained worktree or protected uncommitted files do not require idle services to keep running;
- applies that closeout at PR handoff, after integration, when finishing or pausing a slice, and in both main checkouts and linked worktrees;
- exposes closeout-only pause as its own control path for explicit pause requests, independent of the integration menu, without turning incomplete or failing work into integration authority;
- requires ownership verification, dependency checks, data preservation or verified evidence export, scoped cleanup procedures, and finite retention triggers;
- forbids broad pruning and unauthorized cross-session cleanup, and routes broader periodic runtime-resource inventory to custody or maintenance workflows rather than branch completion;
- copies deferred minors or parked findings into PR descriptions.

Watch: upstream never-committed-file and menu safety improvements remain aligned. Preserve exact-head, custody proof, uncommitted-file protection, and the separation between runtime-resource closeout and worktree deletion.

### `using-git-worktrees`

Retained from upstream: existing-isolation detection, submodule guard, `START_HEAD`, base verification, clean baseline checks, and multi-repo awareness.

Intentional differences:

- repository-declared canonical worktree root wins over native-tool convenience;
- canonical root is the sibling `../_agent-worktrees/<repo-name>/<branch>` tree rather than upstream project-local `.worktrees/` or `worktrees/`;
- bundled `new_worktree.py` creates the canonical worktree, selects the default base, installs dependencies, and supports repository hooks;
- native tools are allowed only when they can satisfy canonical root and base commit, with post-use verification;
- retirement is delegated to `finishing-a-development-branch`.

Watch: upstream native-tool preference is deliberately inverted. Continue importing upstream base-commit and multi-repo protections.

### `inspecting-the-environment`

Plus-only. It performs bounded discovery of shell, path, repository, worktree, authentication, connector, runtime, capability, generated-surface, and mutation-authority facts when those facts can change the next safe action.

Watch: upstream does not own this runtime-safety surface. Keep it narrow; broad environment inventory is not the goal.

### `systematic-debugging`

Retained from upstream: the four-phase root-cause process, red flags, rationalizations, quick reference, and supporting techniques.

Intentional differences:

- adds a guard that reproduction authorizes diagnosis and repair, not new semantics;
- adds a red flag against using one failure to justify unrelated modes, flags, exceptions, or environment-sensitive branches;
- adds a PowerShell `find-polluter` variant;
- ships scenario and pressure-test collateral.

Watch: very close to upstream. Merge upstream corrections directly unless they conflict with the authority guard.

### `test-driven-development`

Retained from upstream: red-green-refactor discipline, test quality guidance, rationalizations, bug-fix example, and debugging integration.

Intentional differences:

- scopes mandatory tests to independent behavior;
- allows pure glue to rely on transitive coverage when proportionate;
- requires the repository's declared complete gate for green verification, with all failures reported by name;
- adjusts the checklist from every function or method to every independent behavior.

Watch: upstream TDD discipline remains aligned. Do not let the proportionate glue exception become a rationalization for untested behavior.

### `verification-before-completion`

Retained from upstream: completion-claim gate, common failures, red flags, rationalization prevention, key patterns, and application boundaries.

Intentional differences: replaces unconditional fresh-per-message evidence with state-bound evidence. Reuse is valid only when the tested state, command scope, environment, and claim are unchanged. Changed state, failure, nondeterminism, environment drift, unresolved concern, or a broader claim requires fresh evidence.

Watch: this is a deliberate semantic replacement of upstream freshness. Do not silently accept upstream wording that forbids all reuse.

### `writing-skills`

Retained from upstream: skill-authoring philosophy, test-driven skill development, bulletproofing, flowcharts, discovery, subagent testing, and reference decomposition.

Intentional differences:

- adds marketplace custody and redistribution boundaries;
- adds source-grounded authority and skill-authoring checklist references;
- routes upstream-derived Superpowers+ maintenance through this divergence inventory;
- adds `new_skill.py` scaffolding, shell wrappers, templates, and authority metadata;
- separates canonical skill source under `skills/<name>/` from plugin membership in `src/plugin-definitions/`.

Watch: upstream authoring improvements should merge. Preserve marketplace custody and scaffolding additions.

### `diagnosing-superpowers`

Retained from upstream: analytical dimensions, evidence citation discipline, injection resistance, scrub and redaction flow, human-approved issue or comment flow, and report templates.

Intentional differences:

- scopes the skill to Codex and Devin Desktop rather than every harness;
- uses repository or host scratch policy rather than a fixed home-directory diagnostic workspace;
- routes delegation through `selecting-a-subagent` and `dispatching-parallel-agents` when authorized, with a disclosed sequential fallback;
- routes GitHub inspection and mutation through marketplace connector-safety skills;
- rewrites session discovery around supported runtime evidence surfaces;
- requires connector-safe handling for sensitive filesystem or archive side effects.

Watch: upstream analytical prompt and safety hardening remains aligned. Preserve supported-runtime routing, authorization gates, and connector-safe evidence handling.

## Plugin-level references

### `references/execution-lane-override.md`

Plus-only. Defines execution-lane authority order, the one-lane rule, and mismatch handling. The plugin-level source copy lives in `src/plugin-definitions/superpowers-plus/files/references/`; synchronized copies exist inside execution skills because installed skills require local references. Keep the copies byte-identical through the repository's shared-reference synchronization path.

### `references/plan-scope-sizing.md`

Plus-only. Distinguishes long-but-well-sliced plans, cross-concern scope that needs a roadmap, and oversized plans inside an epic. It prevents both giant plans and needless tiny-plan fragmentation. Like the execution-lane reference, it has synchronized skill-local copies that must remain byte-identical.

### `references/codex-marketplace-compatibility.md`

Plus-only marketplace doctrine. It defines plugin composition boundaries, provenance custody, publication flow, and what may or may not be added to Superpowers+.

## Retired or deliberately not adopted

| Surface | Disposition | Reason |
|---|---|---|
| `handoff-gates` | `retired` | Numeric plan-readiness and completion gates duplicated upstream builder check, plan self-review, execution verification, and final review. Its useful external-blocker idea survived in `writing-roadmaps`. |
| `superpowers-mega-pack` | `retired` | Not maintained as an active marketplace bundle. |
| Upstream `.superpowers/sdd/` workspace | `replaced` | Superpowers+ uses canonical off-repo scratch custody. |
| Fixed `docs/superpowers/` spec and plan homes | `replaced` | Repository-declared planning and specification homes win. |
| Native-tool-first worktree creation | `replaced` | Canonical sibling worktree custody and base correctness outrank convenience. |
| Upstream in-repo Bash workspace resolution | `replaced` | Superpowers+ retains upstream Bash task extraction and review construction; only the `.superpowers/sdd` workspace-resolution seam moves to canonical off-repo scratch custody. |
| Generic hardcoded subagent routing | `replaced` | `selecting-a-subagent` owns concrete runtime routing. |
| Unconditional fresh verification for every claim | `replaced` | State-bound unchanged proof may be reused. |
| Strict read-only reviewer boundary | `adapted` | Reviewers may perform bounded proof in owned scratch while protecting source and repository state. |
| Coercive upstream bootstrap framing | `replaced` | Superpowers+ uses proportionate routing and explicit fast paths. |
| Unsupported harness references | `retired` | Only maintained runtime guidance is carried. |
| `superpowers:` inline namespace prefixes | `replaced` | Plugin installation supplies namespacing. |

## High-risk merge seams

Pay special attention to these during future upstream rebases:

1. Upstream improvements to brainstorming, writing-plans, SDD references, executing-plans, review prompts, TDD, verification, and writing-skills are usually worth merging even when the file is adapted.
2. Do not overwrite local authority stops merely because upstream permits more autonomy.
3. Do not overwrite off-repo scratch or canonical worktree custody merely because upstream uses in-repo or native-tool convenience.
4. Do not replace concrete runtime routing with generic model tiers.
5. Do not treat marketplace provenance metadata as noise; it is required custody information.
6. Do not delete plus-only tests or pressure assets because upstream lacks them.
7. Do not reintroduce `handoff-gates` or numeric readiness scoring without a fresh design decision.
8. Do not assume textual similarity means semantic alignment. Check the documented disposition for the section being changed.
9. Do not assume textual difference means drift. Check whether this document records the difference as intentional.
10. When upstream adds functionality overlapping a plus-only skill, decide explicitly whether to retain, narrow, or retire the plus surface and record that decision here.
