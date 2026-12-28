---
name: tracked-repo-hooks
description: Use when changing or assessing a repository's tracked pre-commit hook, local validation lane, and hosted exact-head merge gate under its adopted standard.
metadata:
  source-id: tracked-repo-hooks
  source-path: skills/tracked-repo-hooks/SKILL.md
  provenance-name: Tracked Repo Hooks first-party skill
  source-category: first_party
  status: active
  owner: Harley Bartles
license: MIT
---

# Tracked Repo Hooks

For explicit adoption or assessment, inspect the repository's pinned subscription and certification through `repo-standards`, then follow the [tracked hook and CI definition](references/standard.md). Ambient availability does not adopt the standard.

The universal pledge is exact-candidate protection plus exact-head hosted full validation before ordinary merge. Local hook depth is not fixed by the standard: it is an explicit certified repository policy layered on the hosted runner-spend lane. A public/free-minute repository with guaranteed early hosted validation may choose a fast-commit local profile. A private/paid-minute repository may choose a fuller local profile to protect scarce hosted minutes. Do not infer either choice from visibility alone.

Hosted pull-request validation has two explicit cost lanes. A public/free-minute adoption validates draft and ready pull requests without subscribing to ready/draft transition duplicates. A private/paid-minute adoption preserves draft suppression and treats `ready_for_review` as the deliberate validation-spend point. In both lanes, title/body-only edits skip before runner allocation and cannot cancel active validation, while base retargets validate because integration context changed. A base-changing edit invalidates earlier validation even when the head SHA is unchanged. Choose and certify one lane; do not infer it dynamically from repository visibility.

Preserve repository content across platforms. Validate the exact candidate commit state in an isolated checkout and report failures clearly. Checks may create disposable ignored build/test outputs, but must not change maintained files or the candidate index. Put normalization, formatting, generation, and other repairs in explicit command-bus apply targets when a bus is adopted. The hook only rejects or passes; order checks cheapest-first within the selected lane, stop at the first failure, and print its exact repair and recheck command.

An adoption is repository-owned implementation and self-certification, not deployment of a mandatory AOM scaffold. Route the subscription and readable certification from root `AGENTS.md`. Certification names the hook, hosted workflow, hosted cost lane, local hook depth, always-local checks, deferred-to-hosted checks, platform prerequisites and evidence, candidate/unstaged-work handling, normalization policy, agent no-skip rule, exact-head merge evidence, exception ownership, and the measures that prevent lane drift. Every agent changing an affected surface maintains that certification.

Choose only the starter assets that help, or use none:

- [Candidate-preserving Bash hook](assets/hooks/pre-commit) is a fail-closed seed. Adapt its repository-owned check function and install it as the tracked hook. It expects Git Bash on Windows and Bash on Linux. When Git launches the tracked file directly as a hook, preserve its executable bit on platforms that require it.
- [Python text normalizer](assets/normalization/normalize_text.py) operates only on explicitly selected UTF-8 text paths. Adapt its selected paths and line-ending/final-newline policy. The [`.gitattributes` example](assets/normalization/gitattributes.example) is optional policy material, not a required global file.
- [Public/free-minute GitHub Actions hosted-gate example](assets/workflows/github-actions-hosted-gate-public-free.yml) checks out the proposed commit and invokes the hook in hosted mode while validating draft pull requests without ready-transition duplicates.
- [Private/paid-minute GitHub Actions hosted-gate example](assets/workflows/github-actions-hosted-gate-private-paid.yml) uses the same candidate-preserving invocation while skipping draft pull-request events and treating ready-for-review as the deliberate spend point. Each prerequisite step intentionally fails until adapted. Other CI providers may implement the same pledge directly.
- [Optional bus target](assets/targets/repository_gate.py) can be copied and manually registered only when the repository separately adopts command-bus. It forwards one repository-owned candidate-preserving check command for the lane assigned by the repository; it is not an installer, bus ABI, or command registry.

The two hosted-gate examples replace the retired generic `github-actions-hosted-gate.yml` asset.

Assets become repository-owned when copied. Presence does not prove conformance. The hook, normalizer, workflow, and bus target can each be replaced independently if the repo's own approach meets its pinned requirements. V1 consumers continue to follow their pinned definition until an explicit upgrade.

The gate runs in a disposable checkout so author-side ignored files are neither imported nor removed. Checks may leave disposable ignored outputs inside that checkout; maintained candidate changes and private-index changes reject the gate. Hosted CI checks the exact proposed head with the complete merge-blocking lane and its own explicit prerequisite setup.
