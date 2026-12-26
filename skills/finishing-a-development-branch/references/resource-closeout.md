# Resource Closeout

Use this procedure at PR handoff, after integration, and when otherwise finishing or pausing a development slice. It applies whether work occurred in a main checkout or a linked worktree. Runtime-resource closeout is separate from worktree deletion: a worktree can remain available for review or file preservation while unused session-owned services are stopped.

## Ownership scope

Account for significant runtime resources the session created or explicitly owns. Examples include containers, services, temporary databases, volumes, emulators, tunnels, background jobs, port forwards, and platform sandboxes. Do not turn this into a broad environment inventory.

Identify ownership through repository or platform ownership mechanisms, such as a repository command bus, declared local procedures, resource labels, naming conventions, metadata, session or worktree identifiers, or platform ownership records. Explicit user instructions and existing repository or platform ownership rules take precedence. If ownership or evidence is uncertain, hold the resource for resolution instead of cleaning it.

## Dependency checks

Before stopping a resource, check for active requests, processes, tests, and other dependencies. Use the repository or platform's ordinary read-only status, health, log, endpoint, or process inspection route. If a dependency is active or the check is inconclusive, do not stop the resource; retain it with a finite recheck trigger.

## Stop versus data deletion

Stopping a service is not deleting its data. A stopped container, service, database, or emulator can often be restarted, while deleting a volume, database, snapshot, or log store is a separate destructive decision. Preserve data while its purpose is assessed. Authority to stop an unused service is not authority to delete persistent data; permanent deletion requires a repository or platform procedure or explicit human instruction that covers that resource and data.

When data or output may be worthwhile evidence, export it to the repository's designated evidence location and verify the exported copy before deleting the source. Verification means the expected evidence exists at the destination and is readable or otherwise checkable through the repository's normal means. If no designated evidence location exists, report that limitation instead of inventing one. If the purpose of data remains uncertain, preserve it and report the uncertainty.

## Scoped cleanup procedure

Use repository-provided, identity-verified cleanup hooks or procedures when they exist. Confirm that the hook or procedure names the exact resource or ownership scope before mutation, and stop if it reports ambiguous ownership or failed cleanup. Do not disclose secrets in cleanup output.

When no repository procedure exists, use the platform's ordinary scoped control for the exact session-owned resource. Do not prescribe Docker or any other container system for a project that does not use it. Never use broad pruning as a substitute for scoped cleanup.

The existing `worktree-remove` repository hook remains part of worktree removal only. Do not duplicate repository-specific cleanup commands here, and do not use runtime-resource closeout as a back door around the hook's ownership checks.

## Cross-session boundary

Do not clean another session's resources unless explicitly assigned and authorized to reconcile them. Even with that assignment, verify ownership before each mutation and keep the reconciliation scoped. Hold uncertain ownership or evidence for resolution by your human partner or the owning session.

## Retained exceptions and closeout outcome

A complete closeout has no unaccounted session-owned significant runtime resources. Report one of these outcomes for each resource:

- stopped or removed through a scoped procedure, with the verification observed;
- data or evidence preserved, including the export destination and verification, before any source deletion;
- retained with its owner, specific purpose, and a finite release or recheck trigger;
- held because ownership, dependency state, or evidence value is uncertain, with the resolver or decision needed.

"Might be useful" is not a sufficient retention reason. A finite trigger can be a named PR feedback round, completion of a running test or request, a dated recheck, merger of the PR, or another observable event. When the trigger arrives, reassess the resource rather than treating retention as permanent.

## Periodic inventory boundary

A lightweight stale-resource inventory at integration checkpoints can provide leads for this closeout. It is not a prerequisite for starting work or finishing unrelated branch work, and it does not authorize cleaning another session's environment.

Broader periodic runtime-resource inventory belongs in `cleanup-custody` or a repository-owned maintenance workflow, where ownership, retention, and cross-session authority can be assessed explicitly.
