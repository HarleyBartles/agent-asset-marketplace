# ADR 0008: Retire iterative review and unexecuted review plans

**Status:** Accepted

## Context

The iterative-review epic attempted to build a stateful review engine around review-state schemas, node routing, metrics, lens orchestration, and resolved ledgers. The implementation and its governing roadmap and specifications remained in the repository after the workflow direction changed, even though the system was deprecated and no longer supported. A separate deeper-smell review design was approved but never executed. Keeping those artifacts as active planning homes made abandoned work look like current repository direction.

An earlier direction had preserved iterative-review source for possible later refactoring. That direction is superseded: the preserved implementation was not the desired foundation for the current subagent review model, and its continued presence created stale references, maintenance cost, and ambiguity about authority.

## Decision

Remove the deprecated iterative-review implementation, its roadmap and specifications, and the approved but unexecuted deeper-smell review plan and specification. Do not treat those artifacts as current architecture or as a required migration path. Record the abandonment here rather than preserving the abandoned plans as active planning artifacts.

Current review architecture is the lighter orchestrator-and-subagent model: the orchestrator prepares review inputs and task briefs, reviewer profiles define stable role responsibilities, and specialist lenses review only the surfaces to which they apply. Detailed review workflow belongs in the active review skills and routing guidance, not in a resurrected state-machine implementation.

## Consequences

Git history remains the source for the deleted implementation and designs if a future maintainer needs to inspect what was tried. No active skill, generated plugin output, manifest, or repository validation surface may depend on iterative-review. Future review improvements should start from the current orchestrator-and-profile architecture rather than assume the deleted engine will return.

Completed planning artifacts may still be retired when their durable content has been promoted. Abandoned artifacts should not remain in active planning homes merely because they were once approved; when the abandonment itself is architecturally significant, record the decision in this ADR home.

## Current authority

The active review and subagent skills under `skills/`, the routing guidance in `skills/selecting-a-subagent/`, and the repository review runbooks own current review behavior. This record owns only the retirement decision and does not define the detailed replacement workflow.
