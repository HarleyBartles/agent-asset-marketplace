
# Diagnosing Stalled Jobs

## Overview

"Stalled" is almost always a monitoring artifact, not a dead process. Batch workers log at item boundaries and run silent for 10-40 min inside an item. Diagnose from side-effects - files changing, processes accumulating CPU - never from log recency.

## Decision order

0. **Rule out a stale monitor first.** A frozen dashboard/status feed looks identical to a dead job. Compare the status file's *last-write age* against the job's own log progress: if the log is still completing items while the status snapshot sits unchanged, the monitor's writer died - the job is fine. Status writers are a failure mode of their own (unhandled exception kills a background thread silently; see `building-job-dashboards` for the hardened pattern).
1. **Read the per-worker log's last line.** When was it written and what does it say? `START` + elapsed tells you the item and a size-normalized expectation. Per-worker logs only - a shared/aggregate log going quiet means nothing when N workers write elsewhere.
2. **Check child processes.** Is the worker's tool child alive (extractor, builder, copier)? An alive child is the strongest single liveness signal. Its identity and arguments name the phase: a list/inspect invocation = pre-work, an unpack/extract invocation = extraction, the pack/build tool = build.
3. **Sample a growth signal twice.** Pick the phase-appropriate artifact (table below) and sample size/mtime ~10s apart. Any movement = alive. Zero movement = suspect, not convicted.
4. **Sample the child's CPU/I-O delta over ~10s.** Growing CPU or I/O bytes = working. Zero CPU plus a trickle read rate (~hundreds of B/s, near-zero) = dead handle, typically a dropped network session. Zero CPU with *zero* I/O = blocked, not reading at all (see deadlock below).
5. **Distinguish trickle from dead.** A read at KB/s over minutes is a degraded network path, not a dead handle - a longer sample will show slow growth. Dead reads produce zero bytes, full stop.

## Phase reconstruction from side-effects

| Signal observed | Phase |
|---|---|
| Extraction/work dir growing | extract |
| Build output file growing | build |
| `.part`/staging file on the destination, growing | copy |
| Final output exists on destination, worker still busy | cleanup (deleting source + intermediates) |
| Tool child alive, no work artifacts yet | pre-work (listing/inspection) - before the first log line |
| No child, no artifacts, no recent log | truly idle or dead |

## Hang signatures

- **Dead network handle:** child alive, ~0 CPU delta, reads at hundreds of B/s. Killing the child lets the parent's error path log FAIL and move on. Do not kill the worker. (Domain detail: `coordinating-parallel-workers/references/network-shares.md`.)
- **Pipe deadlock:** child blocked writing stdout/stderr that the parent isn't draining. Both sides zero CPU, zero I/O, alive forever. Looks identical to a network hang on process state alone; check whether the invocation redirects to pipes vs files.
- **Prompt block:** tool waiting on console input ("Press ENTER to exit"). Child alive, zero I/O, no work artifacts.

## Corrective escalation

1. Capture evidence first - open handles, a dump if cheap. You get one shot at knowing *why* it hung.
2. Kill the stuck **child** process. A healthy worker logs the failure and advances to the next item.
3. Kill the worker only if it fails to recover after the child dies. Then clean its work dir and relaunch - a resumable job re-enumerates and picks the item back up.

## Common mistakes

- Killing the worker while its child was still making progress - loses the whole in-flight item.
- Treating "idle" on a monitor as worker idle - it may be in a pre-log phase the monitor can't see (the same blind spot `building-job-dashboards` covers).
- Trusting a monitor's "in-flight" list at face value - if the feed is stale, those items finished long ago.
- Reading only the shared log and concluding all workers stopped.
- Declaring a stall on a single sample - always require two samples or a CPU/I-O delta check.
