
# Coordinating Parallel Workers

## Overview

Multi-worker batch jobs stay reliable when each worker is stateless, deterministic, and resumable. The queue is the filesystem; the checkpoint is the existence of each output. No coordinator, no state database.

## Core rules

**Resume by output existence, not bookkeeping.** A worker skips an item when the expected output already exists at a deterministic path derived from the input (e.g. `name.out` beside `name.in`). Relaunch is then the only retry mechanism needed: re-enumerate, fast-skip done items, retry failed and interrupted ones. Never maintain a done-list that can drift from reality.

**Deterministic sharding, no coordinator.** Assign items by SHA-256 of a canonical item key's UTF-8 bytes; interpret the digest as an unsigned integer, then calculate `% worker_count == shard`. Keep the key normalization, algorithm, and worker count the same on every worker launch so assignments remain stable across process restarts and queue changes. Do not use Python's built-in `hash()`, whose randomized seed can change the result between processes. Changing the worker count rebalances items; use rendezvous hashing when assignments must remain stable as workers are added or removed.

**Per-worker log files.** Each worker appends boundary lines - `START <item> (size)`, `DONE <item> (size)`, `FAIL-<reason> <item>` - to its own log. A shared log makes N-1 workers look stalled and creates write contention. Aggregate at read time, never at write time.

**Stage-then-rename output.** Write/copy output to `output.part`, verify it, then rename to the final name. A partial output never appears under a finished name, and a stranded `.part` at full size is safe to promote manually. Use an atomic replace (e.g. `Move-Item -Force`), not a rename that throws when the destination already exists - a failed rename strands a verified `.part` forever.

**Verify before deleting source.** Delete the input only after the output exists, is non-zero, and passes a content check (e.g. expected members present in the built artifact's listing, a checksum, a parseable header). An input deleted on an unverified build is unrecoverable.

**Rebuild triggers compare input mtime vs output mtime.** "Item has inputs" alone rebuilds every item every pass - workers grind for hours producing identical output. Rebuild only when an input is newer than the output.

**Space guard before each item.** Check free space on the work drive against the item's worst-case need; `PAUSE` and retry rather than crash mid-build.

## I/O placement

Put intermediates (extraction, build staging) on the fastest local disk, even when source and destination are both on a network share. Stream the source over the network once into the local work dir. Do not copy the source locally first: the input crosses the network the same number of times either way, but pre-copying adds a full local write+read and roughly doubles the local space requirement.

## Subprocess invocation

Two failure modes to design for:

- **Hung reads.** A tool reading a network file can stall indefinitely on a dead handle. Every long-running tool call needs a timeout, or a single wedged read stops the worker forever (silently - the worker looks idle between log lines).
- **Pipe deadlock.** A child blocked writing stderr/stdout while the parent waits for exit deadlocks with zero CPU on both sides. Drain both streams or redirect to files.

## Heartbeats for long phases

A worker produces no log output between `START` and its outcome - legitimately 10-40 min for large items. Anything monitoring the job must not infer death from silence (see `diagnosing-stalled-jobs`). Optionally emit `PHASE`/`PROGRESS` lines inside long phases; a log-based monitor can only show what the log contains.

## Queue hygiene

- Re-enumerate and sort deterministically at each launch (e.g. by size) so progress is predictable.
- Interrupted mid-item state is cleaned by the worker's own startup: wipe the work dir before the next item.
- Killing a worker mid-item must leave no state the resume can't handle: partial extraction dirs get wiped, `.part` files get overwritten or promoted, final outputs are never half-written.
- When a tool can't stage output (writes the final name directly, e.g. `chdman -o`), the resume side owns partial detection: verify the existing output, delete if bad, reconvert. A size-only check can pass a truncated file - use the format's integrity check where one exists.
- A destination file with the right name but wrong size is a resume gap waiting to happen: treat it as partial, not as a foreign file to preserve. Stage to `.part` so this can't occur.

## Pause and resume a live job

OS-level suspend freezes a worker mid-item with zero lost work - strictly better than kill-and-relaunch when in-flight items cost minutes:

- Windows: `NtSuspendProcess`/`NtResumeProcess` via ctypes (`OpenProcess(0x0800)`), or Sysinternals `pssuspend`.
- POSIX: `SIGSTOP`/`SIGCONT` on the process group - child processes inherit the stop through the worker's own wait.
- Suspended state does not survive a reboot. The resume path must still handle a killed worker's partial output, so treat suspend as the polite option, not a persistence mechanism.
- A suspended worker's status feed stops updating - a monitor should flag that as paused/stale, not dead (see `diagnosing-stalled-jobs`).

## Domain references

Load the matching reference when the job touches that domain:

| Domain | Reference |
|---|---|
| Source or destination on a network share (SMB/NAS) | `network-shares.md` |
| Archive inputs (rar/zip/7z extraction, listing, verification) | `archives-and-7z.md` |
| External tool subprocesses (timeouts, pipes, prompts) | `native-subprocesses.md` |
| PS3 ISO/PKG conversion specifically | `ps3-iso-conversion.md` |
| Disc image -> CHD conversion (chdman, cue generation) | `chd-and-disc-images.md` |
| Deduping/cleaning a second collection against a master | `collection-dedup.md` |
