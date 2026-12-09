---
name: diagnosing-stalled-jobs
description: Use when a long-running job appears stalled or idle, with silent logs, zero throughput, or no visible progress, and its liveness or current phase is unclear.
metadata:
  source-id: diagnosing-stalled-jobs
  source-path: skills/diagnosing-stalled-jobs/SKILL.md
  provenance-name: Diagnosing Stalled Jobs first-party skill
  source-category: first_party
  status: active
  owner: Harley Bartles
  scope: evidence-based liveness and phase diagnosis for long-running jobs
  use_when:
    - a worker is quiet for longer than expected.
    - a monitor reports idle, frozen, or zero progress during active work.
    - deciding how to unstick a job without losing in-flight work.
  do_not_use_when:
    - designing dashboard metrics or worker architecture from scratch.
    - the job is known to be complete or has an explicit failure report.
  related_skills:
    - building-job-dashboards
    - coordinating-parallel-workers
license: MIT
---

# Diagnosing Stalled Jobs

Silence is not proof of failure. Long-running workers can be quiet between item-boundary logs, and a stale monitor can hide healthy progress. Diagnose from side effects and live child processes.

## Quick sequence

1. Compare the status snapshot's write age with the job's own per-worker logs.
2. Check whether a child process is alive and identify its command or phase.
3. Sample a phase-appropriate file or directory twice; growth means work is active.
4. Check CPU and I/O deltas to distinguish slow work, a dead network handle, and a blocked pipe or prompt.
5. Capture evidence, then stop a stuck child before considering the worker itself.

Read [diagnostic workflow](references/diagnostic-workflow.md) for phase signals, hang signatures, and safe corrective escalation. For dashboard feed failures, see `building-job-dashboards`.
