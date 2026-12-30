# P/Invoke and security reference

Deep detail for `using-windows-credential-manager`. Read this when modifying the scripts, debugging retrieval, or evaluating whether a consumption pattern is safe.

## Why cmdkey is not enough

`cmdkey` can create (`/generic:<target> /user:<u> /pass:<s>`), list, and delete credentials, but it has no read-back operation. Worse, `cmdkey /pass:` puts the secret in the command line, which is visible machine-wide in process listings while the process runs. The skill scripts therefore use the Win32 Credential Manager API directly through P/Invoke and never use `cmdkey` for writes.

## The Win32 surface

- `CredRead(target, CRED_TYPE_GENERIC=1, 0, out ptr)` — retrieves. ERROR_NOT_FOUND is 1168.
- `CredWrite(ref CREDENTIAL, 0)` — creates or overwrites. No separate "update" exists; writing is rotation.
- `CredFree(ptr)` — must release the CredRead result.
- `CREDENTIAL.CredentialBlob` is opaque bytes with explicit `CredentialBlobSize`; the scripts store UTF-16LE bytes of the secret with no terminator.
- Persist is `CRED_PERSIST_LOCAL_MACHINE` (2), not ENTERPRISE (3): the credential does not roam with a domain profile. If roaming is ever wanted, that is a deliberate per-credential decision, not a default.

Credentials are per-user. A credential written by the human's session is retrievable by any process running as that same user — including every agent the human runs. That is the intended trust model. It also means any other process running as the user can read these credentials; Credential Manager is a convenience store, not a vault with access control beyond the user boundary.

## What the scripts guarantee, honestly

The guarantee is **no exposure outside the consuming process**, not memory erasure:

- The secret never appears in stdout, stderr, error records, files, or command-line arguments of any process the scripts control — success or failure.
- Plaintext exists transiently inside the retrieving PowerShell process as a .NET string or byte array. Managed strings are immutable and cannot be reliably zeroed; the scripts zero the mutable buffers they control (byte arrays, char arrays, BSTRs) in `finally` blocks, but a determined reader of process memory during those milliseconds could find plaintext. This is inherent to .NET and to the env-var delivery mechanism itself.
- The interactive store path is tighter: bytes are copied straight out of SecureString memory (a BSTR) into the credential blob without creating a managed plaintext string, and the BSTR is zeroed with `ZeroFreeBSTR`.

## Why never command-line arguments

The command line of a running process is readable by any process on the machine (via `Win32_Process` or process explorer tools), regardless of user. Environment variables of a process are readable only by the same user or administrators. Therefore:

- `-AsEnvVar` (scoped to the child, inherited by nothing else) is the default for token-style CLI consumers.
- `-AsStdin` is preferred when the consumer reads secrets from a pipe; the secret never exists in any process environment block.
- Passing a secret as a CLI argument is forbidden even "just once" — it is the worst exposure channel of the three.

## Script contracts and edge cases

- **stdin store contract:** when stdin is redirected, `Store-Credential.ps1` reads exactly one line decoded as UTF-8 (the script sets `[Console]::InputEncoding` accordingly). A non-UTF-8 invoker will mangle non-ASCII secrets. Interactive paste has no encoding issue because the console paste path is UTF-16 internally.
- **stdin use contract:** `-AsStdin` writes the secret exactly, with no trailing newline, then closes stdin. Consumers reading raw stdin get byte-exact content; line-oriented readers still terminate at end-of-stream. The write uses UTF-8 (the wrapper sets console input encoding, which governs the child stream writer on .NET Framework).
- **Secrets are never mutated:** no trimming of whitespace or newlines. If a paste carries a trailing newline, that is what gets stored — the human controls the exact bytes in interactive mode because `Read-Host` ends at Enter and does not include the line ending.
- **`-Arguments` is a raw string:** the caller forms the consumer's full argument tail, quotes included. It is passed verbatim into the child's command line. Example for a PowerShell consumer: `-Arguments '-NoProfile -Command "gh auth status"'`.
- **`-AsPSCredential` is in-session only:** it emits a `PSCredential` object to the pipeline, useful when the calling PowerShell session captures it (`$cred = & Use-Credential.ps1 -Target X -AsPSCredential`). Plaintext never materializes as a string on this path; chars are appended into the SecureString and the char array is zeroed.
- **Deletion** is `cmdkey /delete:<target>` — no secret material involved, but it is destructive and always needs explicit human confirmation.
