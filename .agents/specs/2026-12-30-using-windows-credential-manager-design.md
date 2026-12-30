# using-windows-credential-manager skill design

Status: completed-awaiting-retirement.

## Intent and why

Agents working on a Windows machine regularly need credentials for probing or setup: service logins (jellyfin, tailscale, network shares), MCP server tokens, git/gh recovery when the normal auth path is disconnected. Today the only way to get a secret into play is for the human to paste it somewhere the agent can see — which means the secret lands in conversation logs, transcripts, or shell history. The human should be the only person who ever sees the value. Windows Credential Manager is the natural store: it is per-user, OS-managed, already present, and already used by git.

This is a first-party skill in this marketplace, shipped in the `repo-worker-pack` plugin.

## Goals

- A store flow where the agent picks the credential key, asks the human only for the username, and the human pastes the secret into a surface the agent cannot read: a popped visible terminal when the harness can spawn one, or a copy-paste PowerShell snippet for the human's own shell when it cannot.
- A use flow where the agent consumes a credential without reading, printing, logging, or persisting it: in-process credential objects for PowerShell-native consumers, a scoped environment variable on a spawned child process, or a stdin pipe.
- A verification loop with two distinct meanings: existence (the key is present and its secret is non-zero length — a metadata check) and working (the credential actually opens the lock it is for — proven only by using it against the real service).
- Coverage of rotation (overwrite), deletion, and the no-desktop fallback.

## Non-goals

- Cross-platform secret stores. This skill is Windows-only and its trigger language says so.
- A general secrets-management posture or vault comparison. The skill teaches one store, not a survey.
- Managing credentials that other tools own (git credential manager's own `git:https://...` entries are written by git, not by this skill).

## Anti-goals

- The secret ever appearing in agent context, transcripts, console output, files, command-line arguments, or error messages — including on failure paths. A skill that technically works but leaks the secret in an edge case is a failure.
- The agent deciding it needs to "just read" the credential for convenience. Retrieval plaintext exists only inside the single consuming process, for the minimum lines necessary.

## Constraints

- `cmdkey` is write-only: it stores and lists but cannot read a secret back. Retrieval requires P/Invoke `CredRead`/`CredWrite` against advapi32. The `CredentialManager` PowerShell module would do this too but is an external dependency; the scripts must be dependency-free.
- Command-line arguments of a running process are visible machine-wide in process listings. The secret must therefore never be passed as a CLI argument to any consumer — this is the strongest argument for the env-var and stdin patterns.
- Environment variables of a process are readable by the same user and administrators. Acceptable and documented; the env var lives only for the duration of the spawned child.
- Credentials are per-user: a cred written by the human's session is retrievable by agents running as that user. No elevation is involved or wanted.

## Approaches

- **A. Thin scripts with split audiences (chosen).** Three small dependency-free PowerShell scripts: `Store-Credential.ps1` (human-facing, interactive paste), `Use-Credential.ps1` (agent-facing, marshals the secret into the consumer without exposing it), `Test-Credential.ps1` (existence and metadata, zero secret exposure). SKILL.md carries procedure; a reference doc carries the P/Invoke detail and security rationale. Chosen because the human-facing and agent-facing scripts want opposite ergonomics, and because the P/Invoke marshalling is exactly the kind of fiddly code an agent will rewrite slightly wrong if it is only documented as snippets — and a subtle mistake here is the leak this skill exists to prevent.
- **B. One module-style script with subcommands.** Fewer files, but mixes audiences and invites the agent to invoke the human-facing interactive path in the wrong mode; the no-terminal fallback snippet becomes "paste this then call it" instead of one self-contained block.
- **C. Pure knowledge, no scripts.** Cheapest, but leaks the safety-critical marshalling into per-use improvisation. Rejected: the scripts existing as tested artifacts is the point.

## Decisions

- **Naming scheme.** Keys are `<service>:<qualifier>`, lowercase, two segments. The service is the thing the credential unlocks; the qualifier is the host or instance for multi-instance services, or a purpose word otherwise. Examples: `jellyfin:media.home.lan`, `tailscale:tsnet`, `github:api`, `linear:api`. The agent picks the key from the service it is setting up, states it to the human, and uses the same key for store, test, and use. Keys do not need to match pre-existing Credential Manager entries; consistency within the scheme is what matters.
- **Username handling.** The agent asks the human for the username when one is meaningful (a jellyfin login). For pure tokens with no natural username, the scripts still require a username string because CredWrite does; the agent uses the fixed placeholder `token` and does not ask the human a meaningless question. (My call, correctable.)
- **Store flow.** Agent picks key and states it; collects username; then either (a) pops a visible terminal via `Start-Process powershell` running `Store-Credential.ps1 -Target <key> -UserName <user>`, where the human pastes into `Read-Host -AsSecureString` and the script writes via `CredWrite`, or (b) when no desktop/terminal surface is available, prints the exact invocation for the human to run in their own shell. A last-resort note covers `control /name Microsoft.CredentialManager` for fully GUI fallback. After the human confirms, the agent runs `Test-Credential.ps1` and then probes the real service through `Use-Credential.ps1`. A failed probe loops back to re-store; the agent never inspects the value.
- **Use flow.** `Use-Credential.ps1 -Target <key>` retrieves via `CredRead` and marshals plaintext only inside its own process: `-AsEnvVar <NAME> -Command <cmd>` spawns the consumer with the scoped env var; `-AsStdin -Command <cmd>` pipes it to stdin; PowerShell-native consumers receive a `PSCredential`/`SecureString` without plaintext ever materializing. BSTR memory is zeroed after use. Nothing prints.
- **Test-Credential semantics.** Reports: does the target exist, what username it holds (usernames are not secret), and whether the secret is non-zero length. It performs `CredRead` internally to measure length but exposes only the boolean — never the value or the length itself. (My call that length itself is not exposed; a non-zero boolean is all the verification loop needs.)
- **Rotation and deletion.** Rotation is the store flow again; `CredWrite` overwrites. Deletion uses `cmdkey /delete:<target>` and the skill requires explicit human confirmation for it, consistent with destructive-operation posture.
- **Tests.** pytest invoking the scripts against disposable `wcm-test:*` targets on Windows, cleaned up afterwards. The tests that matter are negative/security tests: the secret must not appear in stdout, stderr, or error output of any script on any path including failures; `Test-Credential` must not emit the value; `Use-Credential` env-var mode must scope the var to the child and not the calling shell. Per repo test policy, each test is proven by mutating the script to leak and watching the test fail.
- **Marketplace shape.** Canonical source at `skills/using-windows-credential-manager/` per first-party skill format: SKILL.md with rich metadata frontmatter, `agents/openai.yaml` wrapper, `references/` for the P/Invoke and security-rationale detail, `scripts/` for the three PowerShell scripts, `tests/` wired per repo skill-test policy. Membership added to `src/plugin-definitions/repo-worker-pack/contents.json`; generated dist output refreshed by the normal builders. The description's trigger language covers: needing to store or use a secret on Windows, setting up MCP/service/CLI credentials, and explicitly excludes non-Windows secret stores.

## Left to the builder

- Exact P/Invoke marshalling and memory-zeroing details inside the scripts.
- How SKILL.md splits procedure between the body and the reference doc, within repo skill-size norms.
- Precise `Start-Process` invocation and how the popped window communicates completion (self-close vs. human closes).
- Whether `Use-Credential.ps1` takes `-Command` as a string or positional remainder arguments.
