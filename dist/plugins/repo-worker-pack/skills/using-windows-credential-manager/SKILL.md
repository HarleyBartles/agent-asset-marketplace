---
name: using-windows-credential-manager
description: Use when storing or using a secret on Windows — setting up credentials for MCP servers, CLI tools, service logins (jellyfin, tailscale, network shares), git/gh recovery, or any task that needs a credential for probing or setup — without the secret ever entering agent context, transcripts, shell history, or command lines. Do not use for non-Windows secret stores, or when the goal is to display or read out a secret's value.
metadata:
  source-id: using-windows-credential-manager
  source-path: skills/using-windows-credential-manager/SKILL.md
  provenance-name: Using Windows Credential Manager first-party skill
  source-category: first_party
  status: active
  owner: Harley Bartles
  use_when:
    - storing a secret on Windows so an agent can use it without seeing it.
    - setting up credentials for MCP servers, CLI tools, or service logins.
    - probing or setup work that needs a credential on a Windows machine.
    - recovering git or gh authentication via a stored credential.
  do_not_use_when:
    - the machine is not Windows or Windows Credential Manager is unavailable.
    - the goal is to read out, display, or copy a secret's value into the conversation.
    - a connected MCP or existing logged-in tool already covers the need.
  related_skills:
    - connector-safety
license: MIT
---

# Using Windows Credential Manager

Store and use secrets on Windows so that the human is the only person who ever sees the value. The agent decides keys, drives the flows, and verifies by use — but never reads, prints, or handles the secret.

Three scripts do the work, all dependency-free PowerShell 5.1:

- `scripts/Store-Credential.ps1` — human-facing store (interactive paste or piped stdin)
- `scripts/Use-Credential.ps1` — agent-facing use (secret marshalled straight into the consumer)
- `scripts/Test-Credential.ps1` — metadata-only existence check

Deep detail (P/Invoke, encoding contracts, honest memory boundaries, why never CLI arguments) lives in `references/pinvoke-and-security.md`. Read it before modifying scripts or inventing a new consumption pattern.

## Red lines — never cross these

- Never print, log, or echo the secret — including on failure paths.
- Never pass the secret as a command-line argument to anything. Process command lines are world-readable.
- Never read the credential "just to check" or "to help". Verification of correctness is using it against the real service, nothing else.
- Never write the secret to a file, env var of your own shell, or pipeline output.

## Key naming

Keys are `<service>:<qualifier>`, lowercase, two segments. The service is what the credential unlocks; the qualifier is the host or instance for multi-instance services, or a purpose word otherwise:

- `jellyfin:media.home.lan`
- `tailscale:tsnet`
- `github:api`
- `linear:api`

The agent picks the key from the service being set up, states it to the human, and uses the same key for store, test, and use. Keys do not need to match pre-existing Credential Manager entries; consistency within this scheme is what matters. Do not create or manage git's own `git:https://...` entries — git credential manager owns those.

## Store flow

1. **Pick the key** per the naming scheme and tell the human what you chose.
2. **Get the username.** Ask the human when a username is meaningful (a jellyfin or service login). For pure tokens with no natural username, do not ask — use the fixed placeholder `token`.
3. **Store**, by the best available surface:
   - If you can spawn a visible terminal on the human's desktop, pop one:
     ```powershell
     Start-Process powershell -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File','<absolute path to Store-Credential.ps1>','-Target','<key>','-UserName','<user>'
     ```
     Tell the human to paste into that window. You cannot read what happens in it — that is the point.
   - If no desktop surface is available, print the exact invocation for the human to run in their own shell:
     ```powershell
     powershell -NoProfile -ExecutionPolicy Bypass -File "<absolute path to Store-Credential.ps1>" -Target <key> -UserName <user>
     ```
   - Last resort, when even paste-into-terminal is impossible: `control /name Microsoft.CredentialManager` opens the GUI for fully manual entry.
4. **Wait for the human to confirm** they have stored it. If they close the window without pasting, nothing exists — your verification will catch it, so never assume.

## Verify — two senses, never by reading

- **Existence** is `Test-Credential.ps1 -Target <key>`: the target exists and holds a non-zero-length secret. Exit 0 exists, 1 absent. If absent after the human "stored" it, loop back to the store step — they may have closed the window or mistyped the target.
- **Working** is using the credential against the real service through `Use-Credential.ps1`: call the jellyfin API, run `gh api user`, do the actual thing the credential is for. Success proves the paste was correct. Failure means loop back and offer re-store. There is no other verification — you never inspect the value.

## Use flow

Pick the mode by what consumes the secret:

- **PowerShell-native consumer:** capture a credential object in-session —
  ```powershell
  $cred = & scripts/Use-Credential.ps1 -Target jellyfin:media.home.lan -AsPSCredential
  ```
  Plaintext never materializes as a string on this path.
- **Token-style CLI tool** (most common: gh, npm, cloud CLIs): scoped env var on the child —
  ```powershell
  scripts/Use-Credential.ps1 -Target github:api -AsEnvVar GH_TOKEN -Command gh -Arguments "auth status"
  ```
  Name the variable what the tool expects. The variable exists only in that child process, only for its lifetime.
- **Pipe-reading tool:** stdin —
  ```powershell
  scripts/Use-Credential.ps1 -Target linear:api -AsStdin -Command some-tool -Arguments "login --token-stdin"
  ```
  Preferred when available: the secret never exists in any environment block.

`-Arguments` is one raw string: you form the consumer's full argument tail, quotes included. Exit code is the child's; exit 3 means the target does not exist.

## Rotate and delete

- **Rotation is the store flow again.** Writing overwrites; there is no separate update.
- **Deletion** is `cmdkey /delete:<target>`. It is destructive — always get explicit human confirmation first, and say which key you intend to delete.
