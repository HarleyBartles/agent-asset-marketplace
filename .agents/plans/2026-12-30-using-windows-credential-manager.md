# using-windows-credential-manager Implementation Plan

**Status:** completed-awaiting-retirement — all five tasks implemented and committed; verification evidence in git history.

> **For agentic workers:** REQUIRED SUB-SKILL: Use subagent-driven-development or executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Create the first-party `using-windows-credential-manager` skill — three dependency-free PowerShell scripts plus procedure knowledge — and ship it in the `repo-worker-pack` plugin.

**Architecture:** Canonical skill source at `skills/using-windows-credential-manager/` per repo first-party skill format. `Store-Credential.ps1` is human-facing (interactive paste or piped stdin), `Use-Credential.ps1` marshals a retrieved secret into a consumer without exposing it, `Test-Credential.ps1` is a metadata-only existence check. All retrieval uses P/Invoke `CredRead`/`CredWrite` against advapi32; no external modules. Tests are pytest invoking `powershell.exe` against disposable `wcm-test:*` targets.

**Tech Stack:** PowerShell (must run on Windows PowerShell 5.1 `powershell.exe`, no modules), Python 3.12 pytest for tests.

**Execution Strategy:** `executing-plans` — native lane chosen by human; tasks are strictly sequential with shared interfaces, and the mutation-proofed negative tests carry the primary verification weight, with one strong whole-branch review at the end.

**Spec:** `.agents/specs/2026-12-30-using-windows-credential-manager-design.md`

## Global Constraints

- Scripts must run on `powershell.exe` (Windows PowerShell 5.1) with zero external dependencies; no `CredentialManager` module.
- The secret must never appear in stdout, stderr, error records, files, or command-line arguments of any process — including failure paths.
- The secret is never mutated: no trimming, no encoding change beyond what CredWrite's blob requires (Unicode/UTF-16 byte-for-byte round trip).
- Key naming scheme: `<service>:<qualifier>`, lowercase, two segments (e.g. `jellyfin:media.home.lan`, `github:api`); pure-token usernames use the fixed placeholder `token`.
- Tests use disposable targets named `wcm-test:<random>` only, created via `cmdkey /generic` and deleted via `cmdkey /delete` in teardown; tests skip unless `sys.platform == 'win32'` and `powershell.exe` is present.
- Never commit real secrets; test secrets are literal throwaway strings like `wcm-test-secret-<n>`.
- Follow `.agents/doctrine/first-party-skills.md` for SKILL.md frontmatter and `agents/openai.yaml`; follow `.agents/contracts/skill-tests.md` for test layout.
- Per `.agents/doctrine/plans.md`: complete all source edits before any `marketplace --apply` regeneration; do not run `ci --check` adjacent to normal commits; never use `--no-verify`.

## Review Focus

- Secret with trailing newline/whitespace from a paste: stored byte-for-byte, no trimming (pinned in tests, Task 2).
- Consumer command that fails or writes copious stderr: wrapper error path must not echo the env var or secret (pinned in tests, Task 3).
- Credential target that does not exist: `Use-Credential` and `Test-Credential` produce clean non-zero exits with no secret material in output (pinned in tests, Tasks 1 and 3).
- Unicode username or secret (e.g. UTF-16 characters): round-trips unchanged through store and retrieve (pinned in tests, Task 2).
- Human closes the popped terminal without pasting: no credential exists; the agent's verification step detects absence rather than assuming success — SKILL.md procedure must state this (Task 4).

---

### Task 1: Test harness + `Test-Credential.ps1`

**Files:**
- Create: `skills/using-windows-credential-manager/scripts/Test-Credential.ps1`
- Create: `skills/using-windows-credential-manager/tests/scripts/conftest.py`
- Create: `skills/using-windows-credential-manager/tests/scripts/test_test_credential.py`

**Interfaces:**
- Consumes: nothing.
- Produces:
  - `Test-Credential.ps1 -Target <string>` — emits one line of JSON to stdout: `{"target":"<target>","exists":<bool>,"userName":"<user or null>","secretNonZero":<bool>}`; exit code 0 when the target exists, 1 when absent, 2 on script error. `userName` and `secretNonZero` are present only when `exists` is true. Never emits secret material or secret length.
  - conftest fixtures for Tasks 2-3: `wcm_target` (a unique `wcm-test:<random>` target name, deletes it via `cmdkey /delete` after the test), `store_test_credential(target, username, secret)` (writes via `cmdkey /generic:<target> /user:<u> /pass:<s>` — acceptable for disposable test secrets), `run_ps1(script, *args, stdin=None)` (runs `powershell.exe -NoProfile -NonInteractive -File <script> <args>`, captures stdout/stderr/returncode).

- [ ] **Step 1: Write the failing tests**

In `test_test_credential.py`:

```python
def test_existing_credential_reports_metadata(store_test_credential, wcm_target):
    store_test_credential(wcm_target, "alice", "wcm-test-secret-1")
    r = run_ps1("Test-Credential.ps1", "-Target", wcm_target)
    assert r.returncode == 0
    data = json.loads(r.stdout.strip())
    assert data["exists"] is True
    assert data["userName"] == "alice"
    assert data["secretNonZero"] is True

def test_missing_credential_reports_absence(wcm_target):
    r = run_ps1("Test-Credential.ps1", "-Target", wcm_target)
    assert r.returncode == 1
    data = json.loads(r.stdout.strip())
    assert data["exists"] is False

def test_output_never_contains_secret(store_test_credential, wcm_target):
    secret = "wcm-test-secret-neverprint"
    store_test_credential(wcm_target, "alice", secret)
    r = run_ps1("Test-Credential.ps1", "-Target", wcm_target)
    assert secret not in r.stdout and secret not in r.stderr
```

Write `conftest.py` with the fixtures above: `pytest.mark.skipif(sys.platform != "win32" ...)` applied module-wide, plus a `powershell.exe` availability skip.

- [ ] **Step 2: Run tests to verify they fail**

Run: `py -3.12 -m pytest skills/using-windows-credential-manager/tests/scripts/ -x -q`
Expected: FAIL — script file does not exist.

- [ ] **Step 3: Implement `Test-Credential.ps1`**

Param block: `[Parameter(Mandatory=$true)][string]$Target`. P/Invoke `CredRead` from advapi32 (CRED_TYPE_GENERIC = 1) into a `CREDENTIAL` struct; read `UserName` string and `CredentialBlobSize`; treat blob size > 0 as `secretNonZero`; call `CredFree` on the pointer. If `CredRead` fails with ERROR_NOT_FOUND (1168), emit exists:false and exit 1. Emit JSON via `ConvertTo-Json -Compress`. Do not marshal the blob itself. (The blob pointer is used only for the size field; the implementation must not copy it into a string.)

- [ ] **Step 4: Run tests to verify they pass**

Run: `py -3.12 -m pytest skills/using-windows-credential-manager/tests/scripts/ -x -q`
Expected: PASS (3 tests).

- [ ] **Step 5: Mutation-proof the no-leak test**

Temporarily edit the script to append the raw blob to stdout; confirm `test_output_never_contains_secret` fails; revert. Note the witnessed result in the commit message body.

- [ ] **Step 6: Commit**

```bash
git add skills/using-windows-credential-manager/
git commit -m "add Test-Credential.ps1 with metadata-only existence checks"
```

---

### Task 2: `Store-Credential.ps1`

**Files:**
- Create: `skills/using-windows-credential-manager/scripts/Store-Credential.ps1`
- Test: `skills/using-windows-credential-manager/tests/scripts/test_store_credential.py`

**Interfaces:**
- Consumes: conftest fixtures from Task 1.
- Produces:
  - `Store-Credential.ps1 -Target <string> -UserName <string>` — interactive mode: prompts for the secret with `Read-Host -AsSecureString`. Redirected-stdin mode (`[Console]::IsInputRedirected`): reads exactly one line as the secret. Writes a generic credential via `CredWrite` with persist `CRED_PERSIST_LOCAL_MACHINE` (2). On success prints exactly `stored target=<target> user=<username>` and exits 0; on failure exits non-zero. Never prints or logs the secret; overwrites existing credentials without prompting.

- [ ] **Step 1: Write the failing tests**

```python
def test_stores_credential_roundtrip(wcm_target):
    r = run_ps1("Store-Credential.ps1", "-Target", wcm_target, "-UserName", "alice",
                stdin="wcm-test-secret-rt\n")
    assert r.returncode == 0
    assert f"stored target={wcm_target} user=alice" in r.stdout
    check = run_ps1("Test-Credential.ps1", "-Target", wcm_target)
    assert json.loads(check.stdout.strip())["secretNonZero"] is True

def test_unicode_roundtrip_byte_exact(wcm_target):
    secret = "wcm-test-\u00fc\u00e9\u4e2d\u6587secret"
    run_ps1("Store-Credential.ps1", "-Target", wcm_target, "-UserName", "alice",
            stdin=secret + "\n")
    # verify byte-exact retrieval by using it as a child env var (Task 3 script
    # not required: compare via CredRead probe written in the test itself, or
    # defer assertion to retrieval; see step 3 note)

def test_output_never_contains_secret(wcm_target):
    secret = "wcm-test-secret-storeleak"
    r = run_ps1("Store-Credential.ps1", "-Target", wcm_target, "-UserName", "alice",
                stdin=secret + "\n")
    assert secret not in r.stdout and secret not in r.stderr

def test_overwrite_replaces_existing(store_test_credential, wcm_target):
    store_test_credential(wcm_target, "alice", "wcm-test-old")
    r = run_ps1("Store-Credential.ps1", "-Target", wcm_target, "-UserName", "alice",
                stdin="wcm-test-new\n")
    assert r.returncode == 0
```

For `test_unicode_roundtrip_byte_exact` the assertion needs a read path: write a tiny inline PowerShell probe in the test itself (python writes a temp .ps1 that CredReads the target and writes the blob bytes to a temp file the test compares byte-for-byte after UTF-16 conversion). The probe is test-only material and lives in the test, not in shipped scripts.

- [ ] **Step 2: Run tests to verify they fail**

Run: `py -3.12 -m pytest skills/using-windows-credential-manager/tests/scripts/test_store_credential.py -x -q`
Expected: FAIL — script does not exist.

- [ ] **Step 3: Implement `Store-Credential.ps1`**

Params: mandatory `Target`, `UserName`. Secret acquisition: if `[Console]::IsInputRedirected`, `[Console]::In.ReadLine()`; else `(Read-Host -AsSecureString)` converted via `SecureStringToBSTR`. Pin: the secret is never trimmed or altered. `CredWrite` with a `CREDENTIAL` struct: Type=1 (generic), TargetName=Target, UserName=UserName, CredentialBlob = UTF-16 bytes of the secret, Persist=2 (local machine). Zero and free the BSTR in a `finally`. Success line and exit codes per interface. Error output must be a fixed message naming only the target and the Win32 error code — never echo input.

- [ ] **Step 4: Run tests to verify they pass**

Run: `py -3.12 -m pytest skills/using-windows-credential-manager/tests/scripts/ -x -q`
Expected: PASS (all tests, Tasks 1-2).

- [ ] **Step 5: Mutation-proof the no-leak test**

Mutate the script to write the secret into the success line; confirm `test_output_never_contains_secret` fails; revert. Witness in commit body.

- [ ] **Step 6: Commit**

```bash
git add skills/using-windows-credential-manager/
git commit -m "add Store-Credential.ps1 with interactive and piped secret input"
```

---

### Task 3: `Use-Credential.ps1`

**Files:**
- Create: `skills/using-windows-credential-manager/scripts/Use-Credential.ps1`
- Test: `skills/using-windows-credential-manager/tests/scripts/test_use_credential.py`

**Interfaces:**
- Consumes: conftest fixtures from Task 1.
- Produces:
  - `Use-Credential.ps1 -Target <string> -AsEnvVar <NAME> -Command <string> [-Arguments <string[]>]` — CredReads the target, spawns `Command` as a child process with environment variable `NAME` set to the secret and the parent environment otherwise inherited; streams child stdout/stderr back; exit code is the child's exit code.
  - `Use-Credential.ps1 -Target <string> -AsStdin -Command <string> [-Arguments <string[]>]` — same but the secret is written to the child's stdin (which is then closed).
  - `Use-Credential.ps1 -Target <string> -AsPSCredential` — no `-Command`; emits a `PSCredential` object to the pipeline for in-session PowerShell consumers; plaintext never materializes in output.
  - Exactly one mode required. Target missing: fixed error message naming only the target, exit 3. The wrapper never prints the secret on any path, including child failure.

- [ ] **Step 1: Write the failing tests**

```python
def test_env_var_scoped_to_child(store_test_credential, wcm_target):
    store_test_credential(wcm_target, "alice", "wcm-test-envsecret")
    r = run_ps1("Use-Credential.ps1", "-Target", wcm_target, "-AsEnvVar", "PROBE_TOKEN",
                "-Command", "powershell.exe", "-Arguments",
                ["-NoProfile", "-Command", "if ($env:PROBE_TOKEN) { 'present' } else { 'absent' }"])
    assert "present" in r.stdout

def test_env_var_not_in_calling_shell(store_test_credential, wcm_target):
    # run the wrapper, then assert the pytest process environment never gained the var
    store_test_credential(wcm_target, "alice", "wcm-test-envscope")
    run_ps1("Use-Credential.ps1", "-Target", wcm_target, "-AsEnvVar", "PROBE_SCOPE",
            "-Command", "cmd.exe", "-Arguments", ["/c", "exit 0"])
    assert "PROBE_SCOPE" not in os.environ

def test_stdin_delivery(store_test_credential, wcm_target):
    secret = "wcm-test-stdinsecret"
    store_test_credential(wcm_target, "alice", secret)
    r = run_ps1("Use-Credential.ps1", "-Target", wcm_target, "-AsStdin",
                "-Command", "powershell.exe", "-Arguments",
                ["-NoProfile", "-Command", "$line = [Console]::In.ReadLine(); if ($line.Length -gt 0) { 'got-stdin' }"])
    assert "got-stdin" in r.stdout

def test_child_failure_no_leak(store_test_credential, wcm_target):
    secret = "wcm-test-failsecret"
    store_test_credential(wcm_target, "alice", secret)
    r = run_ps1("Use-Credential.ps1", "-Target", wcm_target, "-AsEnvVar", "PROBE_FAIL",
                "-Command", "powershell.exe", "-Arguments",
                ["-NoProfile", "-Command", "Write-Error 'child boom'; exit 7"])
    assert r.returncode == 7
    assert secret not in r.stdout and secret not in r.stderr

def test_missing_target_clean_error(wcm_target):
    r = run_ps1("Use-Credential.ps1", "-Target", wcm_target, "-AsEnvVar", "X",
                "-Command", "cmd.exe", "-Arguments", ["/c", "exit 0"])
    assert r.returncode == 3
    assert wcm_target in r.stderr or wcm_target in r.stdout
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `py -3.12 -m pytest skills/using-windows-credential-manager/tests/scripts/test_use_credential.py -x -q`
Expected: FAIL — script does not exist.

- [ ] **Step 3: Implement `Use-Credential.ps1`**

CredRead as in Task 1; marshal the blob to plaintext inside the process only (Unicode string from the blob bytes), `CredFree` immediately after copy. Child spawn via `System.Diagnostics.ProcessStartInfo` with `UseShellExecute=$false`; env mode sets `$psi.EnvironmentVariables[$AsEnvVar]`; stdin mode writes the secret to `StandardInput` then closes it; stdout/stderr streamed through unchanged (the child owns them — the wrapper adds nothing). `-AsPSCredential` builds `[pscredential]::new($userName, $secureString)` from the blob read as a SecureString (append chars into SecureString without a plaintext string where feasible) and writes the object to the pipeline. Zero mutable buffers in `finally`. Pin: never pass the secret in `-Command` or `-Arguments`; the reference doc will explain why (process command lines are world-readable) — but the script cannot enforce consumer misuse, only model the right pattern.

- [ ] **Step 4: Run tests to verify they pass**

Run: `py -3.12 -m pytest skills/using-windows-credential-manager/tests/scripts/ -x -q`
Expected: PASS (all tasks).

- [ ] **Step 5: Mutation-proof the failure-path test**

Mutate the wrapper to include the env value in its own error output when the child fails; confirm `test_child_failure_no_leak` fails; revert. Witness in commit body.

- [ ] **Step 6: Commit**

```bash
git add skills/using-windows-credential-manager/
git commit -m "add Use-Credential.ps1 with env, stdin, and PSCredential consumption modes"
```

---

### Task 4: SKILL.md, reference doc, openai.yaml

**Files:**
- Create: `skills/using-windows-credential-manager/SKILL.md`
- Create: `skills/using-windows-credential-manager/references/pinvoke-and-security.md`
- Create: `skills/using-windows-credential-manager/agents/openai.yaml`

**Interfaces:**
- Consumes: the three scripts' exact interfaces from Tasks 1-3.
- Produces: installable skill knowledge; no runtime interface for other tasks.

- [ ] **Step 1: Write `references/pinvoke-and-security.md`**

Contents: the CREDENTIAL struct layout and P/Invoke signatures used by the scripts; why `cmdkey` is write-only; why secrets never go in command-line arguments (process command lines are world-readable); the honest memory boundary — plaintext exists transiently in the wrapper process as a .NET string and cannot be reliably zeroed, so the guarantee is no exposure outside the process, not memory erasure; env vars readable by same-user/admin; CRED_PERSIST_LOCAL_MACHINE vs ENTERPRISE note.

- [ ] **Step 2: Write `SKILL.md`**

Frontmatter per `.agents/doctrine/first-party-skills.md`: `name: using-windows-credential-manager`; discoverable `description` with use-when triggers (storing or using a secret on Windows, setting up MCP/service/CLI credentials, jellyfin/tailscale/gh-style probing and setup) and do-not-use-when (non-Windows secret stores, reading a secret's value for display); rich `metadata` block (`source-id`, `source-path`, `provenance-name`, `source-category: first_party`, `status: active`, `owner: Harley Bartles`, `use_when`, `do_not_use_when`, `related_skills`); `license: MIT`. Body procedure, in order:

1. **Decide the key**: `<service>:<qualifier>` scheme with examples; state the chosen key to the human.
2. **Get the username**: ask the human when meaningful; use placeholder `token` for pure API tokens without asking.
3. **Store**: if the harness can spawn a visible terminal, pop one with `Start-Process powershell -ArgumentList '-NoProfile','-File','<script>','-Target','<key>','-UserName','<user>'` and tell the human to paste there; otherwise print the exact invocation for the human to run in their own shell. Last-resort GUI fallback: `control /name Microsoft.CredentialManager`.
4. **Verify in two senses**: existence = `Test-Credential.ps1` (exists + non-zero-length secret); working = actually use the credential against the real service via `Use-Credential.ps1`. If the human closed the terminal without pasting, existence fails — loop back to store; never assume. If the probe fails, offer re-store.
5. **Use**: pick the mode by consumer — PSCredential for PowerShell-native, `-AsEnvVar` for token-style CLI consumers (name the var what the tool expects, e.g. `GH_TOKEN`), `-AsStdin` for tools that read secrets from pipes. Never pass the secret as a CLI argument.
6. **Rotate/delete**: rotation is the store flow again (overwrite); deletion is `cmdkey /delete:<target>` and always needs explicit human confirmation first.
7. Red lines, restated compactly: never print, never log, never CLI-arg, never read "just to check" — the probe loop is the only verification of correctness.

- [ ] **Step 3: Write `agents/openai.yaml`**

Follow the brainstorming skill's wrapper as the format model: `interface.display_name: Using Windows Credential Manager`, capability-copy `short_description`, `default_prompt` as a direct instruction naming the skill, `policy.products: [codex]` (match what other repo-worker-pack skills declare — check a sibling), `allow_implicit_invocation: true`.

- [ ] **Step 4: Validate skill structure**

Run: `py -3.12 tools/run.py validate-skill-scripts --check` and `py -3.12 tools/run.py validate-fast --check`
Expected: PASS; fix any structural findings.

- [ ] **Step 5: Commit**

```bash
git add skills/using-windows-credential-manager/
git commit -m "add using-windows-credential-manager skill knowledge and wrapper"
```

---

### Task 5: Plugin membership and regeneration

**Files:**
- Modify: `src/plugin-definitions/repo-worker-pack/contents.json`
- Modify: generated surfaces under `dist/plugins/repo-worker-pack/` (via builder only)

**Interfaces:**
- Consumes: everything above.
- Produces: skill shipped in repo-worker-pack.

- [ ] **Step 1: Add membership entry**

Add to `contents.json` skills array, matching the existing entry shape verbatim: `{"name": "using-windows-credential-manager", "source": "using-windows-credential-manager", "provenance": {"source_category": "first_party", "content_mode": "verbatim", "source_family": "first_party", "copy_expectation": "byte_identical", "provenance_note": "Canonical first-party using-windows-credential-manager skill."}}`.

- [ ] **Step 2: Regenerate**

Run: `py -3.12 tools/run.py marketplace --apply`
Then inspect the diff: only repo-worker-pack surfaces plus catalog noise expected.

- [ ] **Step 3: Verify generation correctness**

Run: `py -3.12 tools/run.py marketplace --check`
Expected: PASS.

- [ ] **Step 4: Run focused tests once more**

Run: `py -3.12 -m pytest skills/using-windows-credential-manager/tests/scripts/ -x -q` and `py -3.12 tools/run.py tests-fast --check`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/plugin-definitions/repo-worker-pack/contents.json dist/
git commit -m "ship using-windows-credential-manager in repo-worker-pack"
```

---

## Self-review notes

- Spec coverage: naming scheme (Task 4 step 2), store flow incl. GUI fallback (Task 4), use flow tiers (Tasks 3-4), two-sense verification (Tasks 1, 4), rotation/deletion (Task 4), tests as security-negative with mutation proof (Tasks 1-3 step 5s), marketplace shape (Tasks 4-5), non-goals respected (no cross-platform, no vault survey).
- Review Focus items each pinned to a task's tests or procedure above.
- Types: script names and parameter names are used identically across tasks; `run_ps1`/`store_test_credential`/`wcm_target` fixtures are defined once in Task 1 and consumed in Tasks 2-3.
