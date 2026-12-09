---
name: coordinating-parallel-workers
description: Use when building or restarting a resumable multi-worker batch job over queued items that must skip completed work, retry failures, and survive interruption.
metadata:
  source-id: coordinating-parallel-workers
  source-path: skills/coordinating-parallel-workers/SKILL.md
  provenance-name: Coordinating Parallel Workers first-party skill
  source-category: first_party
  status: active
  owner: Harley Bartles
  scope: resumable coordination patterns for parallel batch workers
  use_when:
    - designing a multi-worker conversion, extraction, or processing queue.
    - workers must resume after interruption without a central coordinator.
    - partial outputs, retries, or per-worker progress need safe handling.
  do_not_use_when:
    - coordinating interactive tasks that do not process a resumable queue.
    - diagnosing an existing stalled job without changing worker design.
  related_skills:
    - building-job-dashboards
    - diagnosing-stalled-jobs
license: MIT
---

# Coordinating Parallel Workers

Make each worker deterministic, stateless, and resumable. Derive queue state from expected outputs so a relaunch can skip completed items and retry failed or interrupted ones without a separate coordinator.

## Core rules

- Assign work deterministically and keep a separate append-only log for each worker.
- Stage outputs, verify them, then rename to the final path. Verify before deleting an input.
- Rebuild only when an input is newer than its output; check free space before each item.
- Put intermediates on fast local storage and stream network inputs once.
- Time-limit external tools and drain or redirect their output to avoid hung reads and pipe deadlocks.
- Make startup handle partial artifacts so interruption never looks like completed output.

Read [worker patterns](references/worker-patterns.md) for the complete workflow. Load the matching domain reference in `references/` for archives, disc images, deduplication, subprocesses, network shares, or PS3 conversion.
