# Native Subprocess Invocation

Failure modes when workers shell out to external tools, especially from PowerShell on Windows.

## Pipe deadlock

`& tool` in PowerShell wires the child's stdout/stderr into pipes. If the child writes enough output to fill a pipe buffer while the parent waits for exit, both sides block forever - zero CPU, zero I/O, indistinguishable from a network hang on process state alone.

Prevention: drain both streams, redirect to files, or pipe input and sink output (`'' | & tool ... 2>&1 | Out-String` patterns still read synchronously - prefer file redirect for loud tools).

## Every long-running call needs a timeout

A tool stuck on a dead network read hangs forever (see `network-shares.md`). Without a watchdog, one wedged call stops the worker permanently - silently, between log lines. Wrap external calls: run the process, wait with timeout, kill on expiry, log FAIL, retry or move on.

## Path forms

Windows-native binaries reject MSYS/Git-Bash paths (`/d/...`, `//y/...`). Symptom: immediate "Invalid Path" errors with no other context. Always pass native `D:\...` paths to native tools, even when the orchestrating script runs in bash/MSYS.

## Interactive tools

Tools that print prompts ("Press ENTER key to exit", overwrite confirmations) block forever on piped stdin. Symptoms: process alive, zero CPU, zero I/O, no artifacts. Feed empty stdin (`'' | & tool`, `< /dev/null`) or pass the tool's assume-yes flag (`-y`, `/y`, `--batch`). A tool that always prompts on failure will hang on every error it reports.

## Exit codes lie sometimes

Verify outcomes, not just exit codes: an exit 0 can still mean a failed build if the tool treats some failures softly. Check that the expected output file exists, is non-zero, and passes a content check.

## Killing children is recoverable

A well-built worker treats a child's nonzero exit as item failure. Killing a hung child is therefore a safe unstick: the worker logs FAIL and advances. Killing the worker itself loses the in-flight item's progress.
