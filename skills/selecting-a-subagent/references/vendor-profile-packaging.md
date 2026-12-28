# Portable and vendor profile packaging

## Canonical location

First-party portable subagent `.md` profile assets are source-custodied in `skills/selecting-a-subagent/assets/` and copied into generated plugin output. For example:

```
skills/selecting-a-subagent/
  assets/
    implementer.md
    implementer-strong.md
    reviewer.md
    reviewer-fast.md
    reviewer-fixes.md
    reviewer-plans.md
    reviewer-scripts.md
    reviewer-security.md
    reviewer-simplicity.md
    reviewer-skills.md
    reviewer-strong.md
```

Third-party marketplace packs may also ship `.md` profile assets under their own pack `assets/profiles/` directory.

## Installation

First-party portable profiles are installed to the Devin Desktop user-global agents directory by `install_profiles.py`:

```bash
python3 <runtime-skill-path-for-selecting-a-subagent>/scripts/install_profiles.py --apply  # macOS/Linux
py -3 <runtime-skill-path-for-selecting-a-subagent>/scripts/install_profiles.py --apply      # Windows
```

The default target is `~/.config/devin/agents/` on macOS/Linux and `%APPDATA%\devin\agents\` on Windows. Use `--target <dir>` only for isolated scratch installs or another deliberate non-default target. Do not commit the user-global directory to a repo. User-global portable installation is machine-global downstream state rather than branch-scoped state. Installing unmerged candidate profiles for dogfooding is a deliberate human choice because it affects other sessions and requires restart. Restart the IDE before relying on changed installed profiles because profile resolution may be cached.

The four custody lanes are distinct: first-party portable profiles under `skills/selecting-a-subagent/assets/` are copied into generated plugin output and installed user-globally; `.devin/agents/` is user-managed override custody and is not created or modified by the installer; `.agents/agents/reviewer-<lens>.md` is repo-local or plugin-local custody, a consumer-owned lane distinct from user-global portable installation, and the portable installer neither stages nor installs those repo-local profiles (`reviewer-marketplace.md` is not installed by the portable installer); third-party vendor profiles under pack `assets/profiles/` are a separate deployment lane.

## Consumer search paths

Devin Desktop searches these locations for custom profiles:

1. Built-in profiles documented in `devin-desktop-profile.md`.
2. User-global: `~/.config/devin/agents/` (or `%APPDATA%\devin\agents\` on Windows).
3. `.devin/agents/` — user- or repo-local hand-authored overrides.
4. `.agents/agents/` — plugin-local or third-party vendor profiles.

Exact same-name collision resolution is runtime-owned and may change; portable packs should use unique names rather than rely on shadowing. No skill should create or pressure a consumer to create `.devin/agents/`.

## Packaging contract

- First-party portable profiles are source-custodied in the `selecting-a-subagent` pack `assets/` directory.
- Pack `assets/profiles/` is reserved for third-party vendor profiles.
- Shipped profiles intentionally omit `allowed-tools`; reviewers and implementers need runtime write/exec access for scratch reports and verification unless a profile explicitly narrows that access.
- The `install_profiles.py` installer records no provenance entry for first-party profiles; the canonical source is the pack tree. Repo-shape may separately deploy vendor profiles into `.agents/agents/` from Marketplace products selected by that repository.
