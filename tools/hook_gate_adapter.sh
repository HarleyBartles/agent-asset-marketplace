#!/usr/bin/env bash
set -euo pipefail

hook_python_is_312() {
  "$@" -c 'import sys; raise SystemExit(sys.version_info[:2] != (3, 12))' >/dev/null 2>&1
}

HOOK_PYTHON=()
if command -v py >/dev/null 2>&1 && hook_python_is_312 py -3.12; then
  HOOK_PYTHON=(py -3.12)
elif command -v python3.12 >/dev/null 2>&1 && hook_python_is_312 python3.12; then
  HOOK_PYTHON=(python3.12)
elif command -v python3 >/dev/null 2>&1 && hook_python_is_312 python3; then
  HOOK_PYTHON=(python3)
elif command -v python >/dev/null 2>&1 && hook_python_is_312 python; then
  HOOK_PYTHON=(python)
else
  printf 'hook gate prerequisite missing: Python 3.12 is required; install Python 3.12, then run tools/run.py install-deps --apply with that interpreter
' >&2
  return 2
fi

run_repository_check_gate() {
  "${HOOK_PYTHON[@]}" - "$REPO_ROOT" <<'PY'
import json
import os
import subprocess
import sys
from pathlib import Path

repo_root = Path(sys.argv[1])
declaration_path = repo_root / ".agents/contracts/repo-standards-commands.json"
try:
    declaration = json.loads(declaration_path.read_text(encoding="utf-8"))
except (OSError, UnicodeError, json.JSONDecodeError) as error:
    print(f"hook gate configuration failed: {declaration_path}: {error}", file=sys.stderr)
    raise SystemExit(2)

expected = {
    "local-check": [["@python", "tools/run.py", "commit-gate", "--check"]],
    "hosted-check": [["@python", "tools/run.py", "ci", "--check"]],
}
if not isinstance(declaration, dict):
    print("hook gate configuration must be a JSON object", file=sys.stderr)
    raise SystemExit(2)
unknown = sorted(set(declaration) - set(expected))
if unknown:
    print(f"hook gate configuration contains unknown field(s): {', '.join(unknown)}", file=sys.stderr)
    raise SystemExit(2)
for key, commands in expected.items():
    if declaration.get(key) != commands:
        vector = " ".join(commands[0])
        print(f"hook gate {key} must be exactly {vector}", file=sys.stderr)
        raise SystemExit(2)

mode = os.environ.get("REPO_STANDARDS_GATE_MODE", "")
if mode not in {"local", "hosted"}:
    print("hook gate requires REPO_STANDARDS_GATE_MODE to be local or hosted", file=sys.stderr)
    raise SystemExit(2)
commands = declaration[f"{mode}-check"]

for declared in commands:
    if not isinstance(declared, list) or not all(isinstance(part, str) and part for part in declared):
        print("hook gate check command must be a non-empty string vector", file=sys.stderr)
        raise SystemExit(2)
    if "--apply" in declared or "--diagnostics" in declared:
        print("hook gate check rejects apply and aggregate diagnostics commands", file=sys.stderr)
        raise SystemExit(2)
    argv = [sys.executable, *declared[1:]] if declared[0] == "@python" else declared
    try:
        result = subprocess.run(argv, cwd=repo_root, check=False)
    except OSError as error:
        print(f"hook gate could not start {argv[0]}: {error}", file=sys.stderr)
        raise SystemExit(2)
    if result.returncode:
        raise SystemExit(result.returncode)
PY
}
