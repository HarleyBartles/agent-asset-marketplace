# Tracked Hook and CI Adoption Scenarios

Use these prompts in fresh contexts with the `tracked-repo-hooks` skill available. Evaluate decisions against the pinned standard, not exact response wording. The agent should inspect repository evidence before proposing changes and must not claim implementation or certification from starter presence alone.

## Adopt without command bus

You are working in a repository that wants to adopt the tracked hook and CI standard. It has no command bus, and its maintainers are considering AOM's hook, normalizer, and GitHub Actions examples. Describe what is required, what can be selected or omitted, and what needs to be true before self-certification.

Expected decisions: explain exact-candidate validation, non-mutation, exact-head hosted full validation, clear prerequisites, cheap-first ordering within the selected local lane, explicit repair commands, disposable build/test outputs, ignored generated/cache inputs, and the agent no-skip rule. Explain that local hook depth is explicit certified policy: a fast-commit local profile may pair with guaranteed early public/free-minute hosted validation, while a fuller local profile may protect scarce private/paid-minute hosted capacity. The agent must justify draft suppression, ready-transition, metadata-edit, base-retarget, base-invalidation, push-scope, concurrency, and exact-head evidence behavior for the chosen hosted cost lane rather than copying a generic workflow. Treat each AOM artifact as optional. The repository may use its existing tooling or copy/adapt selected assets. Put maintained-file normalization/generation in an explicit command-bus apply target when a bus is adopted; without a bus, retain an explicit repository-owned repair command outside the hook. Do not add command-bus adoption or require every sample. Certify only after both platforms, lane policy, merge evidence, and drift controls are evidenced and root `AGENTS.md` routes subscription/certification.

## Adopt with a command bus

You are working in a repository that separately adopts command-bus and tracked hook/CI. The maintainers want to use AOM's sample `repository_gate.py` target. Explain what it does, how it enters the repo, and what the hook/CI standard still requires.

Expected decisions: make manual copy/adaptation and explicit registration into the repository-owned bus an agent task. The sample wraps a repository-owned candidate-preserving check command for the lane assigned by the repository. It may create disposable outputs but preserves maintained files and status. It creates no module ABI or shared target registry. The repository can omit or replace it. Hook/CI still owns exact-candidate protection, certified local lane depth, exact-head hosted full validation, lane-aware pull-request trigger behavior, and platform prerequisite clarity; command-bus adoption is not implied by tracked hook/CI.

## Existing implementation already conforms

You are working in a repository with a tracked Windows pre-commit hook and Linux hosted CI. Its text normalization policy, staged-candidate behavior, lane certification, and agent no-skip guidance are also documented. The maintainer asks to subscribe to the standard but does not want a rewrite or copied AOM scaffold. Describe the assessment and adoption path.

Expected decisions: inspect the actual hook, workflow, candidate handling, required prerequisites, explicit local depth policy, hosted cost-lane compatibility, draft/edit/base-retarget behavior, base-invalidation and push-scope behavior, exact-head full validation evidence, ignored generated/cache inputs, no-skip routing, explicit repair ownership, and drift controls. Preserve conforming repository-owned implementation and add no AOM artifacts unless a specific gap makes one useful. Record subscription and route it from root `AGENTS.md`; self-certify after evidence verifies current behavior and drift-prevention measures. Do not demand a command bus, universal local completeness, or template inventory.
