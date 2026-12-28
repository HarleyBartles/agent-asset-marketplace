# Marketplace Generation Playbook

## When

Use when canonical plugin source, bundle manifests, marketplace inventory, or generated projections change.

## Required capabilities

- Provide the workflow capability to refreshing installed skills.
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

- [Custody and marketplace doctrine](../doctrine/custody-and-marketplace-doctrine.md)

## Local commands and paths

Run `py -3.12 tools/run.py marketplace --apply` after changes to `skills/`, `shared/`, or `src/plugin-definitions/`.

Editable inputs are canonical skills under `skills/`, reusable resources under `shared/`, and plugin definitions under `src/plugin-definitions/`. `py -3.12 tools/build_marketplace.py --apply` assembles complete plugin packages under `dist/plugins/`; the marketplace target also updates catalog and inventory surfaces. Manifests, bundle manifests, and built plugin trees stay generator-owned. Consumer plugin payloads are fetched and cached by the harness, not copied into `.agents/skills/`. `py -3.12 tools/run.py ci --apply` is the explicit full local reconciliation route; the commit hook uses check-only validation lanes and never repairs or stages output.

## Evidence contract

Marketplace manifests and installed projections contain the intended current source behavior; installed-skill and canonical validation checks are current.

## Prohibited combinations

Do not hand-edit generated manifests, bundle manifests, or installed skills. Do not treat a generator change as proof until its output changes as intended.

## Runbook routing

- [Implementation](../runbooks/implementing.md)
- [Code review](../runbooks/code-review.md)
