# Script entrypoint contract

## Read when

Read when creating or backfilling an agent-facing script, especially one that must run in multiple shells or invoke mutation behavior.

## Contract

Put core behavior in one portable owner, normally Python. Do not add Bash or PowerShell wrappers merely to invoke that owner. Add a shell entrypoint only when it owns shell-specific behavior, such as shell detection, terminal or process orchestration, environment mutation, or integration with commands that are naturally shell pipelines, or when an upstream or published invocation contract requires that shell shape.

When a shell entrypoint delegates to a portable owner, keep it thin: resolve the runtime, translate shell syntax, and delegate. When shell behavior is the reason the entrypoint exists, own that behavior directly rather than faking delegation. Entrypoints that expose the same operation must have equivalent arguments, exit behavior, and observable results. Make behavior deterministic, support --check for safe inspection where meaningful, and test the core plus each shell entrypoint that exists.

For skills adapted from upstream, upstream script content is the baseline. Take an unmodified upstream script when behavior is aligned. When behavior intentionally diverges, patch the upstream script rather than writing a parallel wrapper. Plus-only scripts follow upstream conventions, including no-extension Bash entrypoints and Git Bash as the supported Windows Bash host.

Do not make an installer prune authored local skills, local guides, or other declared source custody. Installation and marketplace bundle are runtime concerns; authored content remains in its canonical repository home. Scripts must not import installed skill trees or user caches as source.

Before a script writes, follow [mutation-script-safety.md](mutation-script-safety.md). Keep temporary outputs in external scratch custody and let repository-local policy supply repository-specific paths, commands, CI, and exceptions.
