# Tracked Hook and CI Standard

**Standard ID:** `tracked-validation-hook`

## Pledge

The repository maintains a tracked pre-commit hook and hosted CI that protect the exact candidate and the exact proposed merge head. Agents do not skip the hook. The local hook depth must be an explicit certified repository policy, while exact-head hosted full validation remains the ordinary merge gate. Windows local execution and Linux hosted execution prove the repository requirements assigned to their respective lanes without silently omitting prerequisites.

## Required implementation

- Validate the exact candidate in a disposable checkout and private index. Load gate configuration and adapters from that candidate, never from unstaged edits. Preserve all author checkout state. Checks may create disposable ignored build and test outputs in the isolated checkout, but must not alter maintained candidate files or its index. Gates must not rely on stale ignored inputs from the author checkout.
- Run exact-head hosted full validation on the proposed commit before ordinary merge. The hosted lane includes tests, integration tests, lint, generation checks, and other merge-blocking validation required by the repository. A skipped or not-run workflow is not green merge evidence.
- Declare and certify the local hook depth as repository policy. The local lane may be fast or fuller, but its selected checks must run completely within that lane; do not infer the lane from repository visibility or hosting cost.
- Provide required infrastructure and prerequisites on both platforms. Missing requirements fail clearly rather than silently omitting checks.
- Put normalization, formatting, generation, and other maintained-file repairs in explicit command-bus apply targets when a bus is adopted. The hook rejects a candidate that needs repair; it never repairs or stages it. A passing gate may create disposable ignored build/test outputs, but must leave maintained candidate files and its private index unchanged.
- Order checks from cheapest to most expensive within the selected local lane and stop at the first failing check. Name the failed check and command, preserve its status and output, and print the exact focused repair and recheck commands when available. Expensive test/build setup starts only after preceding checks pass.
- Prohibit hook skipping by agents. The repository owns its hook, candidate materialization, lane selection, and drift controls.
- If command bus is adopted, the bus owns its CLI contract. A hook may call a conforming bus target through an agent-integrated implementation.
- AOM adoption requires root `AGENTS.md` routing to subscription and certification.

## Hosted cost lanes, trigger policy, and local depth

Hosted free/paid lane names describe runner-spend timing. They do not automatically imply local hook depth. Local depth is a separate explicit policy layered on top of the hosted trigger policy and exact-head merge evidence rule.

A public/free-minute repository may start hosted validation early and on every code update. In that pairing, a fast-commit local profile may pair with guaranteed early hosted validation because the exact-head hosted full run supplies heavyweight merge evidence without consuming scarce paid minutes.

A private/paid-minute repository may deliberately withhold hosted validation until a ready-for-review or equivalent spend point. In that pairing, a fuller local profile may protect scarce paid hosted minutes by catching integration failures before the first deliberate hosted run. Even in this profile, the hook should remain cheap-first and should not become so slow that agents rationally bypass it.

The adopting repository explicitly chooses and certifies one hosted pull-request cost lane. Do not infer the lane from repository visibility at runtime. The lane choice changes when validation may spend hosted runner capacity; it does not weaken exact-candidate protection or the exact-head hosted full-validation merge gate.

Workflows must not use an unfiltered all-branch push trigger that bypasses draft suppression or duplicates pull-request validation. If push validation is included, scope it to protected integration branches or another explicitly certified non-duplicating path.

### Public/free-minute lane

Use this lane where ordinary GitHub-hosted pull-request validation is free for the repository. Pull-request trigger types are `opened`, `reopened`, `synchronize`, and `edited`; do not subscribe to `ready_for_review` or `converted_to_draft`. Draft and ready pull requests validate on open, reopen, and code synchronization. An edit validates only when it changes the pull-request base. Title/body-only edits skip validation jobs before runner allocation. Protected-branch push and manual dispatch behavior remain repository-owned.

Validation-relevant events share the ordinary validation concurrency group. A metadata-only edit uses a run-specific concurrency group so it cannot cancel active validation. A base retarget uses the ordinary validation group because validation in the new integration context supersedes stale validation.

### Private/paid-minute lane

Use this lane where hosted runner minutes are scarce or billed. Pull-request trigger types are `opened`, `reopened`, `synchronize`, `edited`, and `ready_for_review`; do not subscribe to `converted_to_draft`. Draft open, reopen, synchronize, and base-retarget events skip before runner allocation. Non-draft open, reopen, synchronize, base-retarget, and `ready_for_review` events validate. Title/body-only edits skip before runner allocation and use run-specific concurrency as in the public lane.

A pathological ready-to-draft-to-ready roundtrip can restart validation because static event data cannot prove equivalent validation is already running without an API probe. Keep `ready_for_review` in the ordinary validation concurrency group so such events do not run parallel duplicates; do not claim perfect deduplication for that edge.

### Exact-head evidence and exceptions

The lane rules decide when hosted validation starts and which evidence is fresh; they do not by themselves make validation target-base-aware. If validation commands depend on the target branch, the adoption must fetch and pass the actual pull-request base, or certify a fixed ordinary integration target and treat retargets away from that target as outside the ordinary merge path.

A skipped metadata-only workflow is not validation evidence. Before ordinary merge, identify a full hosted validation run that completed successfully on the exact current pull-request head after the current base ref was established. Here the base ref means the selected target branch; this rule does not by itself impose strict up-to-date validation every time that branch advances. Missing, pending, failed, stale-head, stale-base, and metadata-only skipped checks are not green. A code change invalidates prior validation; a base-changing edit invalidates earlier validation even when the head SHA is unchanged; a title/body-only edit does not.

Branch protection, rulesets, required checks, and merge queues are adopter-owned hardening choices. This standard requires truthful exact-head evidence and lane-aware trigger behavior, not one GitHub protection configuration.

A hosted-check exception is narrow: external GitHub outage, workflow infrastructure failure unrelated to the candidate, or wrong status aggregation after a full successful run on the unchanged exact head. It requires explicit human authorization in the current task, exact PR/base/head and run evidence, fresh independent same-head review, local complete-gate execution where technically possible, a residual-risk statement, and post-merge verification. Any head or merge-candidate change invalidates the waiver.

The certification must name the selected hosted cost lane, local hook depth, always-local checks, deferred-to-hosted checks, and the reason they are compatible. It must also state how the exact-head hosted full validation result is proven before merge.

## Conditional obligations

When CI exists and the repository adopts another standard that requires a checker in CI, include it in the exact-head hosted full validation. A bus implementation is optional and does not alter this standard's exact-candidate or merge-evidence promises.

## Self-certification

Identify the tracked hook and hosted workflow, the selected local hook depth, always-local checks, deferred-to-hosted checks, and prerequisites on Windows and Linux. Explain how the staged candidate, unrelated working changes, and ignored generated inputs are handled. Name the selected public/free-minute or private/paid-minute lane, its draft and pull-request event behavior, and the exact-head full-run evidence required before merge. Describe how agents learn and follow the no-skip rule, how local depth remains compatible with the hosted runner-spend lane, who may authorize the narrow hosted-check exception, and how exact-head merge evidence is maintained. Branch-protection or ruleset enforcement is certified as adopter-owned hardening when present, but is not required.

## Subscription and continuing certification

Record this standard's ID, source repository, immutable commit, definition path, and certification reference in `.agents/contracts/operating-standards.json`. The readable certification defaults to `.agents/contracts/standards-certification.md` and states where the implementation lives, what agents must preserve, how drift is prevented, and what evidence is mechanical or judgment-based. Every agent changing an affected surface maintains the certification. Using these paths does not adopt the separate agent doctrine/contracts standard. AOM adoption also requires root `AGENTS.md` routing to these records.

## Optional AOM assets

AOM ships optional, independently selectable examples in the `tracked-repo-hooks` skill package:

- `assets/hooks/pre-commit`: candidate-preserving Bash hook with a fail-closed repository-owned check seam. Copy and adapt it, or implement another tracked hook. Preserve its executable bit when Git launches the tracked file directly. The starter is lane-agnostic because it delegates the repository-owned gate command.
- `assets/normalization/normalize_text.py`: standard-library Python normalizer for explicitly selected UTF-8 paths, with `--check` and `--apply`. Repositories choose scope and policy. `gitattributes.example` is optional.
- `assets/workflows/github-actions-hosted-gate-public-free.yml`: optional GitHub Actions example for the public/free-minute lane. Draft pull requests validate; ready/draft transition events are not subscribed; metadata-only edits skip without cancelling validation.
- `assets/workflows/github-actions-hosted-gate-private-paid.yml`: optional GitHub Actions example for the private/paid-minute lane. Draft pull-request events skip, `ready_for_review` is the deliberate validation-spend point, and metadata-only edits use the same isolated-concurrency behavior. These examples replace the retired generic `github-actions-hosted-gate.yml`; their prerequisite steps fail until adapted, and neither requires an AOM runtime checkout.
- `assets/targets/repository_gate.py`: optional check-only command-bus target sample. Manually copy and register/adapt it only if command-bus is also adopted. It forwards a repository-owned candidate-preserving check command for the lane the repository assigns to it and defines no shared module ABI, configuration contract, or installation behavior.

None is required by the pledge. A repository can implement the invariants in its existing tools or adopt any subset of these examples. Copied material is adapted, maintained, and certified by the repository. Presence of any starter is not evidence of compliance. Do not add a fixed command JSON, source submodule, or the retired shared-checkout mutation-intent flag as an obligation.
