# Skill Authoring Playbook

## When

Use when creating or changing a marketplace skill.

## Required capabilities

- Create or update reusable skills with appropriate scope and supporting resources.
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

- [Skill standards policy](../doctrine/skill-standards-policy.md)

## Local commands and paths

Canonical marketplace skills live under `skills/<skill-id>/`; reusable resources live under `shared/`; product membership lives under `src/plugin-definitions/<plugin>/contents.json`. Repository-authored skills live under `.agents/skills/<skill>/` and need no separate inventory. Read `writing-skills/references/local-and-marketplace-custody.md` and `source-grounded-authoring.md` when custody or source decomposition matters.

Scaffold through `writing-skills/scripts/new_skill.py`, regenerate marketplace-wide changes with `py -3.12 tools/run.py marketplace --apply`, and refresh installed skills through the canonical marketplace target. MCP wrapper skills use the `using-<x>-mcp` name, a reference router, `agents/openai.yaml`, an icon, and a tool-surface reference.

For a targeted marketplace skill update, run `py -3.12 tools/update_skill_artifacts.py --skill <pack>/<skill>`. After adding or moving an MCP-wrapper skill, run `py -3.12 tools/new_plugin.py --sync mcp-usage-pack` before the marketplace and installed-skill refreshes.

## Evidence contract

Frontmatter, references, scripts, provenance, bundle manifests, installed projections, and focused tests agree.

## Prohibited combinations

Do not edit generated installed skills as source.

## Runbook routing

- [Implementation](../runbooks/implementing.md)
- [Code review](../runbooks/code-review.md)
