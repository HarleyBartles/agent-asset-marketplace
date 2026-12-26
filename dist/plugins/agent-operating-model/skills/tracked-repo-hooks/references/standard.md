# Tracked Hook and CI Standard

**Standard ID:** `tracked-validation-hook`

## Pledge

The repository maintains a tracked pre-commit hook and hosted CI that run one complete validation gate with equivalent checks and failure criteria. Agents do not skip the hook. Windows local execution and Linux hosted execution prove the same repository requirements before changes merge; the certified cost lane controls when pull-request hosted validation starts, not whether parity is required.

## Required implementation

- Run the complete required gate in both the Windows hook and Linux hosted CI, including tests, integration tests, lint, generation checks, and other merge-blocking validation.
- Provide required infrastructure and prerequisites on both platforms. Missing requirements fail clearly rather than silently omitting checks.
- Have the hook assess the exact candidate tree that will be committed in a disposable checkout and private index. Load gate configuration and adapters from that candidate, never from unstaged edits. Preserve all author checkout state. Checks may create disposable ignored build and test outputs in the isolated checkout, but must not alter maintained candidate files or its index. Gates must not rely on stale ignored inputs from the author checkout.
- Have hosted CI assess the committed counterpart. Keep check coverage and failure criteria equivalent while allowing platform-specific adapters where needed. Derive ignored generated/setup inputs from the checked-out commit before using them as evidence.
- Put normalization, formatting, generation, and other maintained-file repairs in explicit command-bus apply targets when a bus is adopted. The hook rejects a candidate that needs repair; it never repairs or stages it. A passing gate may create disposable ignored build/test outputs, but must leave maintained candidate files and its private index unchanged.
- Order checks from cheapest to most expensive and stop at the first failing check. Name the failed check and command, preserve its status and output, and print the exact focused repair and recheck commands when available. Expensive test/build setup starts only after preceding checks pass.
- Prohibit hook skipping by agents. The repository owns its hook, candidate materialization, canonical gate, and drift controls.
- If command bus is adopted, the bus owns its CLI contract. A hook may call a conforming bus target through an agent-integrated implementation.
- AOM adoption requires root `AGENTS.md` routing to subscription and certification.

## Hosted pull-request cost lanes

The adopting repository explicitly chooses and certifies one hosted pull-request cost lane. Do not infer the lane from repository visibility at runtime. The lane choice changes when validation may spend hosted runner capacity; it does not weaken the complete-gate parity pledge.

### Public/free-minute lane

Use this lane where ordinary GitHub-hosted pull-request validation is free for the repository. Pull-request trigger types are `opened`, `reopened`, `synchronize`, and `edited`; do not subscribe to `ready_for_review` or `converted_to_draft`. Draft and ready pull requests validate on open, reopen, and code synchronization. An edit validates only when it changes the pull-request base. Title/body-only edits skip validation jobs before runner allocation. Protected-branch push and manual dispatch behavior remain repository-owned.

Validation-relevant events share the ordinary validation concurrency group. A metadata-only edit uses a run-specific concurrency group so it cannot cancel active validation. A base retarget uses the ordinary validation group because validation in the new integration context supersedes stale validation.

### Private/paid-minute lane

Use this lane where hosted runner minutes are scarce or billed. Pull-request trigger types are `opened`, `reopened`, `synchronize`, `edited`, and `ready_for_review`; do not subscribe to `converted_to_draft`. Draft open, reopen, synchronize, and base-retarget events skip before runner allocation. Non-draft open, reopen, synchronize, base-retarget, and `ready_for_review` events validate. Title/body-only edits skip before runner allocation and use run-specific concurrency as in the public lane.

A pathological ready-to-draft-to-ready roundtrip can restart validation because static event data cannot prove equivalent validation is already running without an API probe. Keep `ready_for_review` in the ordinary validation concurrency group so such events do not run parallel duplicates; do not claim perfect deduplication for that edge.

### Exact-head evidence and exceptions

A skipped metadata-only workflow is not validation evidence. Before ordinary merge, identify a full hosted validation run that completed successfully on the exact current pull-request head. Missing, pending, failed, stale-head, and metadata-only skipped checks are not green. A code change invalidates prior validation; a title/body-only edit does not.

Branch protection, rulesets, required checks, and merge queues are adopter-owned hardening choices. This standard requires truthful exact-head evidence and lane-aware trigger behavior, not one GitHub protection configuration.

A hosted-check exception is narrow: external GitHub outage, workflow infrastructure failure unrelated to the candidate, or wrong status aggregation after a full successful run on the unchanged exact head. It requires explicit human authorization in the current task, exact PR/base/head and run evidence, fresh independent same-head review, local complete-gate execution where technically possible, a residual-risk statement, and post-merge verification. Any head or merge-candidate change invalidates the waiver.

## Conditional obligations

When CI exists and the repository adopts another standard that requires a checker in CI, include it in the complete gate. A bus implementation is optional and does not alter this standard's parity promise.

## Self-certification

Identify the tracked hook and hosted workflow, demonstrate equivalent checks and prerequisites on Windows and Linux, and explain how the staged candidate, unrelated working changes, and ignored generated inputs are handled. Name the selected public/free-minute or private/paid-minute lane, its draft and pull-request event behavior, and the exact-head full-run evidence required before merge. Describe how agents learn and follow the no-skip rule, who may authorize the narrow hosted-check exception, and how parity is maintained. Branch-protection or ruleset enforcement is certified as adopter-owned hardening when present, but is not required.

## Subscription and continuing certification

Record this standard's ID, source repository, immutable commit, definition path, and certification reference in `.agents/contracts/operating-standards.json`. The readable certification defaults to `.agents/contracts/standards-certification.md` and states where the implementation lives, what agents must preserve, how drift is prevented, and what evidence is mechanical or judgment-based. Every agent changing an affected surface maintains the certification. Using these paths does not adopt the separate agent doctrine/contracts standard. AOM adoption also requires root `AGENTS.md` routing to these records.

## Optional AOM assets

AOM ships optional, independently selectable examples in the `tracked-repo-hooks` skill package:

- `assets/hooks/pre-commit`: candidate-preserving Bash hook with a fail-closed repository-owned check seam. Copy and adapt it, or implement another tracked hook. Preserve its executable bit when Git launches the tracked file directly.
- `assets/normalization/normalize_text.py`: standard-library Python normalizer for explicitly selected UTF-8 paths, with `--check` and `--apply`. Repositories choose scope and policy. `gitattributes.example` is optional.
- `assets/workflows/github-actions-hosted-gate-public-free.yml`: optional GitHub Actions example for the public/free-minute lane. Draft pull requests validate; ready/draft transition events are not subscribed; metadata-only edits skip without cancelling validation.
- `assets/workflows/github-actions-hosted-gate-private-paid.yml`: optional GitHub Actions example for the private/paid-minute lane. Draft pull-request events skip, `ready_for_review` is the deliberate validation-spend point, and metadata-only edits use the same isolated-concurrency behavior. These examples replace the retired generic `github-actions-hosted-gate.yml`; their prerequisite steps fail until adapted, and neither requires an AOM runtime checkout.
- `assets/targets/repository_gate.py`: optional check-only command-bus target sample. Manually copy and register/adapt it only if command-bus is also adopted. It forwards a repository-owned complete candidate-preserving check command and defines no shared module ABI, configuration contract, or installation behavior.

None is required by the pledge. A repository can implement the invariants in its existing tools or adopt any subset of these examples. Copied material is adapted, maintained, and certified by the repository. Presence of any starter is not evidence of compliance. Do not add a fixed command JSON, source submodule, or the retired shared-checkout mutation-intent flag as an obligation.
