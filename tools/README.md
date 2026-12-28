# tools

Small helper scripts belong here.

Agent-facing policy for this directory lives in [.devin/rules/tools.md](../.devin/rules/tools.md).

Canonical task runner:

- `tools/run <target>... [--check | --apply] [--base-ref <ref>] [--verbose]` — dependency-aware runner that composes the marketplace generators and validators. On Linux/macOS/WSL/Git Bash use `./tools/run`; on Windows PowerShell use `.\tools\run.ps1`. Direct invocation requires a validated Python 3.12 interpreter: `py -3.12 tools/run.py` on Windows, or `python3.12 tools/run.py` where that executable name selects the correct interpreter. The individual `.py` files below are implementation details.

Useful targets:

- `tools/run commit-gate --check` / `tools/run.ps1 commit-gate --check` — fast non-mutating local commit lane used by the tracked hook.
- `tools/run ci --check` / `tools/run.ps1 ci --check` — complete non-mutating CI gate, including integration and shipping validation.
- `tools/run marketplace --apply` / `tools/run.ps1 marketplace --apply` — regenerate all marketplace surfaces.

Keep tooling minimal and focused on validation or lightweight asset handling.

## CLI contract

Every `tools/*.py` file that is meant to be run directly (it has an `if __name__ == "__main__":` guard) must:

- respond to `--help` with a `usage:` line and a `read-only`, `mutating`, or `mixed` classification in its description;
- respond to `--check` as the default, read-only, idempotent mode;
- respond to `--apply` if it is classified `mixed` or `mutating`;
- support `--force` if it may overwrite an existing, drifted surface;

`tools/validate_tool_cli.py --check` is the contract gate and is run by `tools/run.py ci --check`.
