---
name: building-job-dashboards
description: Use when building or fixing a status dashboard for long-running jobs, or when progress, remaining counts, current items, worker state, or freshness appear misleading.
metadata:
  source-id: building-job-dashboards
  source-path: skills/building-job-dashboards/SKILL.md
  provenance-name: Building Job Dashboards first-party skill
  source-category: first_party
  status: active
  owner: Harley Bartles
  scope: truthful progress metrics and worker-state dashboards
  use_when:
    - implementing or repairing a monitor for a long-running job.
    - a dashboard reports zero rate or remaining work while workers are active.
    - a current-item list, worker state, or status snapshot may be stale.
  do_not_use_when:
    - building dashboards unrelated to long-running jobs.
    - investigating an apparent stall without changing the dashboard.
  related_skills:
    - coordinating-parallel-workers
    - diagnosing-stalled-jobs
license: MIT
---

# Building Job Dashboards

Show what the job is doing and how much remains using observable state. A dashboard should never infer completion from logs when it can rescan the actual work store.

## Core rules

- Count remaining work from missing expected outputs in the real store; do not subtract log counts.
- Measure progress in bytes when item sizes vary. Use one all-time rate and derive ETA from remaining bytes.
- Derive worker phase from artifacts and live child processes, not log position alone.
- Show snapshot age and flag stale status. A frozen feed can make a healthy job look stalled.
- Keep filesystem and process scans in a background refresh; serve cached results to page requests.

Use [operational guidance](references/operational-guidance.md) for phase signals, feed reliability, rendering, and honesty checks. For live diagnosis, use `diagnosing-stalled-jobs`.
