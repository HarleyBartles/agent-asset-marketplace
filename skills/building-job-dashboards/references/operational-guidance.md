
# Building Job Dashboards

## Overview

A dashboard's job is to answer "is it working, what is it doing, how much is left" truthfully. Every number must trace to a real computation on real state. If the page says zero remaining while workers still work, the metric is wrong - not the workers.

## Metrics

**Remaining: rescan the source of truth.** Count items lacking their expected output on the real store (files without a sibling output). Never compute `total - done` from logs - log arithmetic drifts from reality the moment anything is skipped, deleted, or retried. Guard empty collections: summing over an empty set returns null in many shells/languages (e.g. PowerShell's `Measure-Object -Sum` on an empty dir), which parses into `?` or a false-zero unless explicitly handled.

**Progress in bytes, not items.** Item sizes vary 5-10x; a file-count bar misrepresents the job. Keep item counts as secondary decoration only.

**One rate: all-time.** `completed source bytes / total elapsed since job start`. A trailing-window rate reads zero during every long silent phase (items run 10-40 min with no completions) and misleads constantly. ETA = `remaining bytes / all-time rate`. Do not show a second recent-window rate beside it.

## Worker state

Derive phase from observable side-effects plus live child processes, never from log position alone:

| Evidence | Phase |
|---|---|
| Work/extraction dir growing | extract |
| Build output file growing | build |
| `.part` on destination, under 100% | copy |
| `.part` at ~100% but rename/deletes pending | finalizing |
| Final output on destination, worker still busy | cleanup |
| Tool child in a list/inspect invocation before any log line | listing - the pre-log gap |
| No child, no artifacts | idle |

The listing gap matters: between one item's `DONE` and the next `START`, the worker inspects the next item. A log-only dashboard shows "idle" for minutes while a child process proves real work - and it can even name the item. See `diagnosing-stalled-jobs` for the same state table in manual form; `coordinating-parallel-workers/references/` holds domain-specific phase signatures (network shares, archive tools, subprocess quirks).

## The status feed is a failure mode of its own

A frozen snapshot is indistinguishable from a stalled job - the single worst lie a dashboard can tell:

- **The status writer can die silently.** An unhandled exception in a background writer thread (file-lock collision, serialize error) kills the thread, not the job. The job keeps running; the page keeps rendering last-known values with no hint of age. Wrap every status write in a catch-all that logs the error to the job log - a `status write failed` line beats a silent freeze.
- **Atomic replace needs retries on Windows.** `tmp.replace(status.json)` collides with a reader holding the file open between polls (OSError/sharing violation). Write-tmp + retry the replace 3-5 times with a short sleep before giving up.
- **Backup write on every completion.** In addition to the timed writer, flush status after each finished item - one surviving path keeps the feed alive even if the timer thread dies.
- **Badge staleness, loudly.** Show the snapshot's age, and when it exceeds the write cadence by a wide margin (e.g. >60s on a 1.5s writer) turn a warning red: `STATUS STALE, check the worker`. The status should say "stale" instead of making your human partner guess "stuck".
- **Dashboard process persistence.** Agent-spawned background processes get reaped across session boundaries (shell exits 127, detached processes orphaned-and-killed). Expect to relaunch; keep the relaunch as a one-liner. Scheduled tasks need admin; a Startup-folder entry only survives reboots - ask your human partner which they want before installing either.

## Rendering

- **Percent on every progress bar**, overall and per-worker. A bare bar invites "how far is it?" - the number is free.
- **Elapsed timers computed server-side per refresh.** A client-side ticking counter flashes blank every time the page re-renders the row. If a live tick is wanted, update only the text node and re-base from the server timestamp each refresh - never animate derived values like ETA.
- **Failure lists self-heal.** Key failures by normalized item stem; a later `DONE` for the same stem clears the earlier `FAIL`. Users should see the list shrink as retries succeed, without manual cleanup.
- **Remove panels for jobs that aren't running.** A finished/stopped job's panel reads stale data and actively misleads.
- **Background the heavy scans.** Filesystem walks and process queries belong in a background thread on a slow cadence (60-120s); page refresh serves cached state fast.

## Honesty checks

Sanity-test every rendered number against ground truth before trusting the page:

- remaining = 0 while workers are busy → remaining computation is broken (usually a null/empty aggregation)
- rate = 0 during a live job → windowed rate hitting a silent phase
- worker "idle" for long stretches → missing a phase the detector can't see (pre-log tool runs, cleanup)
- `?` values → a parse path that throws on empty input instead of reporting honestly
- pct > 100 after a restart → kill races and manual rescans leave duplicate lines in append-only done logs; count `unique(done) ∩ todo`, never raw line counts
- same in-flight items and percent for minutes → status writer dead; check the status file's mtime against the job log before concluding the job stalled (see `diagnosing-stalled-jobs` step 0)

## Common mistakes

- "Now processing" lists built from open `START` entries in a shared log - stale entries present finished or failed items as current. Per-worker state only.
- Refreshing the DOM faster than the data changes - flicker, wasted renders, misleading freshness.
- Reporting rates and ETAs from item counts when item sizes differ wildly.
- Dashboard reading a snapshot of work state older than the scan cadence implies - show the scan timestamp so staleness is visible.
