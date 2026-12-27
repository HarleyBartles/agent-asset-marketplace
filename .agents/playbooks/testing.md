# Testing Playbook

## When

Use when behavior changes, tests are authored, or validation is selected.

## Required capabilities

- Use behavior-focused tests to guide changes.
- Verify the completed tree and report evidence.

## Optional capabilities

None.

## Required repository-owned skills

None.

## Optional repository-owned skills

None.

## Composition

Resolve the stated capabilities against skills available at runtime, under the binding doctrine and local evidence requirements. Stop and report if a required capability has no suitable provider. This playbook does not own a lifecycle stage.

## Doctrine and contracts

- [Repository command contract](../contracts/repo-standards-commands.json)

## Local commands and paths

Run focused tests from the changed skill's `skills/<skill-id>/tests/` directory. Pressure cases are evaluated with the relevant skill; their run results remain transient. Canonical test lanes are `tests-fast` for measured fast build/repository behavior, `tests-integration` for Git, hook, nested-pytest, and slower end-to-end behavior, and `tests-shipping` for packaged output. `tests-build` and `tests-repository` remain focused compatibility suites. The commit hook runs `tests-fast`; hosted exact-head CI runs all three canonical lanes. The pressure-runner unit suite is `tests/evaluation-harness/` and runs when its tooling changes. Marketplace generation correctness requires `py -3.12 tools/run.py marketplace --check`; normal commits rely on the tracked hook for the fast candidate lane. Default pytest discovery covers the build, repository, and shipping directories.

## Evidence contract

New behavior has a witnessed red-green cycle and the relevant focused or complete gate passes.

## Prohibited combinations

Do not substitute a green unrelated test for the changed behavior.

## Runbook routing

- [Implementation](../runbooks/implementing.md)
- [Code review](../runbooks/code-review.md)
