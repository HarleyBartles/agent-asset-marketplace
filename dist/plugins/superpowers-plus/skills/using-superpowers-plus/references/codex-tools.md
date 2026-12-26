## Subagent dispatch in current Codex

The verified current child-dispatch surface is `collaboration.spawn_agent` with `fork_turns`. Trust your actual tool list and `functions.list_agent_models` over any table, including this one, when they disagree.

- **Spawning:** give children a clean context with `spawn_agent {fork_turns: "none"}` when a self-contained brief or an authorized override is needed. The default `"all"` copies the parent transcript into the child and inherits the parent model and reasoning. `fork_turns` accepts only `"all"` and `"none"`; do not use a positive turn count. Full-history forks reject `model` and `reasoning_effort` overrides. The schema has no `profile`, `agent_type`, or service-tier field; reviewer and implementer names are semantic roles rather than native tool parameters.
- **Fix rounds:** resume the implementer with `followup_task` - it assigns follow-up work and starts a turn if the child is idle; a running child receives the task at a message boundary. Never dispatch a fresh implementer on the theory that a spawned agent cannot be messaged again.
- **Lifecycle:** the verified current tool list has no `close_agent`. Do not call legacy lifecycle tools; use `list_agents`, `wait_agent`, `interrupt_agent`, `send_message`, and `followup_task` according to their live schemas.
- **Model names:** never copy a model name from a skill, table, or old session into `spawn_agent` without checking it against `functions.list_agent_models`. Astra is not used for subagents under the current cost policy even when exposed.

## Waiting on children

`wait_agent` is an event subscription, not a poll: a long wait wakes the moment a child produces mailbox activity, with the same latency as a short one. Short-timeout polling buys nothing and costs a tool call — and a context rebill — per poll. In measured sessions, roughly two-thirds of all wait calls were short polls that timed out.

- While you still have local work, do not wait at all. A completed child's final answer is pushed into your mailbox and arrives with your next turn.
- When you are genuinely idle with children outstanding, wait in bounded stretches: `wait_agent` with `timeout_ms` 300000-600000 (5-10 minutes). After each stretch — wake or timeout — post one status line, run `list_agents`, and chase any child that finished without reporting. Never stack polls shorter than five minutes; the event subscription wakes a bounded stretch just as fast as a short one.
- Completion mail cannot wake an idle controller (it is delivered without triggering a turn); covering that idle window is `wait_agent`'s only job. A stretch that times out with no activity is your cue to reconcile, not to shorten the next stretch.

## Model routing on spawns

Inherit the parent model and reasoning by default. Set `model` or `reasoning_effort` only when the user, applicable repository instructions, or applicable skill instructions explicitly authorize an override. When a model override is authorized, set `model` and `reasoning_effort` explicitly together: setting `model` alone resets the child's effort to that model's default rather than preserving the parent's effort.

If your Codex installation supports machine-level subagent defaults and you want that machine policy, ask your human partner to configure `~/.codex/config.toml` explicitly. This is optional local policy, not a substitute for checking `functions.list_agent_models` or for honoring override authority:

```toml
[agents]
default_subagent_model = "<a current Luna, Terra, or Sol model from the live inventory>"
default_subagent_reasoning_effort = "medium"
```

## Environment Detection

Skills that create worktrees or finish branches should detect their environment with read-only git commands before proceeding:

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
BRANCH=$(git branch --show-current)
```

- `GIT_DIR != GIT_COMMON` → already in a linked worktree (skip creation)
- `BRANCH` empty → detached HEAD (cannot branch/push/PR from sandbox)

See `using-git-worktrees` Step 0 and `finishing-a-development-branch` Step 2 for how each skill uses these signals.

In Codex App, a manual `git worktree add` leaves the App task bound to the parent checkout: its diff view, branch, and PR controls keep showing the parent while your commands write elsewhere. Native task or worktree tools may be deferred, so search the actual tool catalog before deciding none is available. If a native tool cannot satisfy the repository's canonical root or base and you fall back to `git worktree add` or the bundled helper, tell your human partner before the first write and run every later command in the worktree path. Codex CLI's `create_worktree` does not move the task either: use the `workspaceRoot` it returns, and pass `ref` when the work needs a base other than the remote default branch.

## Codex App Finishing

When the sandbox blocks branch/push operations (detached HEAD in an externally managed worktree), the agent commits all work and informs the user to use the App's native controls:

- **"Create branch"** — names the branch, then commit/push/PR via App UI
- **"Hand off to local"** — transfers work to the user's local checkout

The agent can still run tests, stage files, and output suggested branch names, commit messages, and PR descriptions for the user to copy.
