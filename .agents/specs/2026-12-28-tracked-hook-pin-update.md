# Tracked hook standard pin update

Status: approved by the user on 2026-12-28.

## Purpose

PR #362 merged the revised `tracked-validation-hook` standard, including explicit hosted cost lanes, exact-head evidence rules, and merge-commit validation. The repository subscription still pins the pre-slice definition because a pin cannot name its own merge result. This slice adopts the now-published definition by updating the subscription pin, structural checker pin, and readable certification together.

## Scope

- Pin `tracked-validation-hook` to `d3bcfff295747cc4187fa145f70e0b1ac7c79b26`, the merge commit on `main` that published the revised definition.
- Update `tools/check_agent_standards.py` so its certified-pin enforcement accepts the same immutable commit.
- Update `.agents/contracts/standards-certification.md` so the readable certification names the same pin and no longer describes the pin as intentionally pre-slice.
- Perform successor-slice artifact ingress in the first substantive commit: retire completed artifacts whose full scope shipped, preserve active roadmap work, and remove stale inbound links.

## Non-goals

- Do not change the standard text, hook, workflow, command lanes, or marketplace assets in this slice.
- Do not retire the active portable-profile-sanity roadmap or its active design; future slices remain live work.
- Do not use the updated pin as proof of semantic compliance by itself. Certification remains a repository-owned assessment.

## Evidence and validation

The implementation already exists on `main` through the merged hook-performance and hosted-cost-lane slices. The old and new definitions were compared before this design was written. Validation uses the existing structural adoption tests: after the subscription pin changes without the checker pin, those tests must reject the mismatch; after the checker and certification are updated, they must pass. The normal tracked hook supplies the fast candidate lane for the implementation commit, and exact-head hosted validation remains required before merge.

## Artifact retirement decision

The successor base contains completed artifacts for the merged commit-hook-fast-lane and hosted-ci-cost-lanes slices. Their durable content has already been promoted into the standard, certification, workflow, hook, tests, runbooks, and generated output. The portable-profile-sanity roadmap remains active, but its Slice 1 plan is complete and can be retired independently after recording its merged PR and removing the stale plan link from the roadmap.
