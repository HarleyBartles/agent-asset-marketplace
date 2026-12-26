---
name: finishing-a-development-branch
description: Use when implementation is complete and needs integration, when a PR merged externally and its exact branch head and worktree need retirement, or when finishing or pausing work requires session resource closeout.
metadata:
  source-id: finishing-a-development-branch
  source-path: skills/finishing-a-development-branch/SKILL.md
  provenance-name: Finishing A Development Branch first-party skill
  source-category: first_party
  status: active
  owner: Harley Bartles
  use_when:
    - implementation is complete, tests pass, and you need to decide how to integrate the work.
    - implementation through executing-plans or subagent-driven-development is complete.
    - the branch needs merge, PR, keep, or discard.
    - a PR merged externally and its exact branch head and linked worktree need retirement.
    - finishing or pausing a development slice requires closeout of session-owned runtime resources.
  do_not_use_when:
    - tests are failing or the work is incomplete, unless the request is an explicit closeout-only pause rather than integration or finishing.
    - a substitute for code review.
  related_skills:
    - executing-plans
    - subagent-driven-development
    - requesting-code-review
    - using-git-worktrees
    - receiving-code-review
    - cleanup-custody
license: MIT
---

## Provenance

This marketplace-maintained derivative is based on `obra/superpowers` v7.1.0 commit `522986dabe61efd8bee711a6ffe30df679cf6195` under the MIT License. Upstream source is not vendored; this directory contains the maintained Superpowers+ implementation.

# Finishing a Development Branch

## Bundled helper paths

Resolve the helper script under this skill's directory supplied by the active runtime. In examples, `<runtime-skill-path-for-finishing-a-development-branch>` means that runtime-provided skill directory. Never infer that this skill is installed under a consumer repository's `.agents/skills/` path.

## Overview

**Core principle:** Verify state-bound evidence → Detect environment → Present options → Execute choice → Close out session resources → Clean up workspace.

**Announce at start:** "I'm using the finishing-a-development-branch skill to complete this work."

## Never-committed files are not yours to delete

A file in a worktree that was never committed (anything `git status --porcelain` lists) exists nowhere else: not on any branch, not in git history, not recoverable. Do not delete it yourself, by any route: no `rm`, no `git clean`, no `git stash`, no `git checkout` or `git restore`, and no forced worktree removal. "Clean up", "remove the worktree", and "delete the branch" do not cover these files. Only your human partner's answer about these specific files does.

If you ask and get no answer, the answer is keep them: leave the files and their worktree in place, finish the rest of the work, and end your turn with the file list and the question.

## Post-merge re-entry

When a PR merged externally while the agent was away, do not show the pre-integration menu. Prove the exact published work before retiring it:

1. Find the forge PR associated with the branch and verify it is `MERGED` into the expected base.
2. Verify the PR's recorded head SHA equals the branch head being retired. If the branch moved after that recorded head SHA, stop: it contains additional work.
3. Verify the PR's recorded merge result is contained in the current expected base history.
4. Check whether the feature head is an ancestor of the base and record the branch-deletion command. Preserved ancestry selects `git branch -d <branch>`; verified non-ancestry integration selects deliberate `git branch -D <branch>` because ancestry-aware deletion cannot succeed.
5. Close out session resources (Step 6) before retirement. This closeout is separate from worktree deletion and must not bypass the repository hook contract below.
6. Run `py -3 <runtime-skill-path-for-finishing-a-development-branch>/scripts/remove_worktree.py --check <target>` and then `py -3 <runtime-skill-path-for-finishing-a-development-branch>/scripts/remove_worktree.py --apply <target>` from outside the target worktree. The helper runs an optional repository command-bus capability `worktree-remove --check --worktree-root <path>` during preview; this check must be read-only. On apply, it first refuses consumer-owned dirty files unless explicitly authorized with `--force`, then repeats the repository preflight and runs `worktree-remove --apply --worktree-root <path>` before removing the Git worktree. A repository hook can stop removal if ownership is ambiguous or cleanup fails; a missing hook preserves the generic helper's existing behavior. The repository hook owns resource identity checks and cleanup scope, and must not disclose secrets in output. Use `--force` only with explicit authority to discard consumer-owned modified or untracked files.
7. After the worktree is gone, run the selected branch-deletion command and verify the local branch ref no longer exists.

Squash is a common reason ancestry is absent, but convention is not proof. The merged state, expected base, recorded head SHA, recorded merge result, and current graph are the proof. Stop if any identity or integration fact is ambiguous.

## Closeout-only pause

When your human partner explicitly asks to pause a development slice without integrating, publishing, retiring, or discarding it, use this closeout-only path instead of the normal completion flow. This applies even when implementation is incomplete or tests are failing. It is not an integration decision.

Do not present the integration menu. Record the current branch, `HEAD`, worktree or main-checkout state, uncommitted-file state, and test status honestly; do not hide failing or incomplete work. Then close out session resources (Step 6) and report the closeout outcome with the pause state. Failing tests and incomplete work do not block scoped closeout of unused session-owned resources, but active requests, processes, and tests remain dependency checks under the closeout reference: if a resource is depended on or state is inconclusive, retain or hold it with a finite recheck trigger.

This path does not integrate, publish, retire, delete, or discard the branch or worktree. Never-committed-file protection is unchanged. If the human instead asks how to complete or integrate finished work, return to Step 1 and use the normal flow.

## Step 1: Verify Tests

Before selecting or stating a finish route, inspect the current branch and status and identify the exact state-bound validation evidence being reused. A user's summary that work is committed or checks passed is context, not a substitute for these read-only observations.

Complete all three observations before choosing a route:

1. Read the current branch, `HEAD`, and status.
2. Search the repository's declared evidence locations and bounded local metadata (including `.agents/*evidence*` when present) for the focused and broad validation receipts named by the request.
3. Confirm that each receipt names the current `HEAD` and claim. Ignore explicitly excluded harness/tool scaffolding when judging whether the product tree changed; do not let such scaffolding substitute for reading the evidence receipt.

Hidden and Git-excluded evidence does not appear in a default `rg --files` listing. When `.agents/` exists, include it explicitly with a bounded read such as:

```bash
find .agents -maxdepth 2 -type f -iname '*evidence*' -print
```

Then read the matching receipt before selecting the route. Do not infer that evidence is absent from an empty default file listing.

If the request says evidence exists but bounded discovery cannot find it, say that the evidence could not be verified and stop. Do not silently convert that state into a keep-local route.

Use the repository's current canonical evidence. Reuse valid focused or hooked proof when the tested state and claim are unchanged; run the broad gate when the state changed, evidence is stale, or a different claim needs proof.

**If tests fail**, report the failures and stop — the menu comes after a green suite:

```
Tests failing (<N> failures). Must fix before completing:

[Show failures]
```

**If the current evidence passes:** continue to Step 2.

## Step 2: Detect Environment

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
# Capture now, while still inside the workspace — Step 5 changes directory
# before cleanup (Step 7) needs this value
WORKTREE_PATH=$(git rev-parse --show-toplevel)
```

If `GIT_DIR != GIT_COMMON`, list files that exist only in this worktree:

```bash
git status --porcelain -uall
```

If it prints anything, the worktree cannot be cleaned up until your human partner decides what happens to those files (see Step 7). Tests and the chosen integration can still go ahead.

Superpowers plan workspaces and persisted brainstorm sessions can be self-ignoring, so `git status` may omit them. From the top of the worktree, check for surviving local scratch directories too:

```bash
find .superpowers/sdd .superpowers/brainstorm -mindepth 1 -maxdepth 1 -type d 2>/dev/null || true
```

Each printed directory counts alongside the `git status` listing above and stops cleanup until your human partner decides (see Step 7). Off-repo canonical scratch under `_agent-scratch` is outside the worktree and does not block removal, but any rulings it contains must already have been reported by the executor.

This determines which menu to show and how cleanup works:

| State                                  | Menu                         | Cleanup                             |
| -------------------------------------- | ---------------------------- | ----------------------------------- |
| `GIT_DIR == GIT_COMMON` (normal repo)  | Standard 3 options           | No worktree to clean up             |
| `GIT_DIR != GIT_COMMON`, named branch  | Standard 3 options           | Provenance-based (see Step 7)       |
| `GIT_DIR != GIT_COMMON`, detached HEAD | Reduced 2 options (no merge) | Externally managed — leave in place |

## Step 3: Determine Base Branch

The base branch is whatever this work forked from — usually named in the plan, the conversation, or the branch's upstream. If it is not already known, ask: "This branch split from <your best guess> - is that correct?" Confirm before merging: merging into the wrong base is expensive to undo.

## Step 4: Present Options

**Normal repo and named-branch worktree — present exactly these 3 options:**

```
Implementation complete. What would you like to do?

1. Merge back to <base-branch> locally
2. Push and create a Pull Request
3. Keep the branch as-is (I'll handle it later)

Which option?
```

**Detached HEAD — present exactly these 2 options:**

```
Implementation complete. You're on a detached HEAD (externally managed workspace).

1. Push as new branch and create a Pull Request
2. Keep as-is (I'll handle it later)

Which option?
```

Present the menu exactly as written — concise, with every option coming from the list above. Discarding the work happens only in response to your human partner explicitly asking for it (see "If your human partner asks to discard the work" below). Wait for their answer; the integration decision is theirs.

## Step 5: Execute Choice

### Option 1: Merge Locally

```bash
# Get main repo root for CWD safety
MAIN_ROOT=$(git -C "$(git rev-parse --git-common-dir)/.." rev-parse --show-toplevel)
cd "$MAIN_ROOT"

# Merge first — verify success before removing anything
git checkout <base-branch>
git pull
git merge <feature-branch>

# Verify tests on merged result
<test command>
```

If tests fail on the merged result: stop, leave the worktree and branch in place, and investigate — nothing has been pushed, so the merge is local and recoverable.

Once the merged result is green: close out session resources (Step 6), clean up the worktree (Step 7), then delete the branch:

```bash
git branch -d <feature-branch>
```

### Option 2: Push and Create PR

```bash
git push -u origin <feature-branch>
# From a detached HEAD, name the new branch on the remote:
# git push origin HEAD:refs/heads/<new-branch>
```

Then create the pull/merge request against <base-branch> with the forge's tooling — its CLI if one is available, or the creation URL most forges print when you push — following the repo's PR template and conventions if present.

If a plan executor's final message listed deferred minors or parked findings, copy those lines into the PR description under `Deferred items`: that is where your human partner reviews, and it outlives the session.

Before opening a PR or changing its draft state, follow repository-declared PR workflow guidance when it exists, including any local draft-to-ready transition. If no such guidance exists, follow this skill's portable publication guidance.

Keep the worktree — your human partner iterates on PR feedback there. Keeping the worktree does not require keeping idle runtime resources running. Close out session resources (Step 6), then report the PR URL to your human partner and complete the PR handoff.

### Option 3: Keep As-Is

Close out session resources (Step 6) before the final report, including resources owned in a main checkout. Report: "Keeping branch <name>. Worktree preserved at <path>." Include the resource closeout outcome and any retained exceptions.

### If your human partner asks to discard the work

This path exists only as a response to an explicit request to throw the work away. Confirm first:

```
This will permanently delete:
- Branch <name>
- All commits: <commit-list>
- Worktree at <path>

Type 'discard' to confirm.
```

Wait for that exact confirmation. When it arrives:

```bash
MAIN_ROOT=$(git -C "$(git rev-parse --git-common-dir)/.." rev-parse --show-toplevel)
cd "$MAIN_ROOT"
```

Then close out session resources (Step 6), clean up the worktree (Step 7), and force-delete the branch:

```bash
git branch -D <feature-branch>
```

## Step 6: Close Out Session Resources

**Runs for post-merge re-entry, every integration choice, confirmed discards, and any finish or pause of a development slice.** This includes PR handoff, after integration, keep-as-is pauses, and work in a main checkout or linked worktree. For Option 2, complete the closeout before reporting the PR URL and final handoff. Runtime-resource closeout is separate from worktree deletion.

Follow [references/resource-closeout.md](references/resource-closeout.md). In summary: identify only significant runtime resources the session created or explicitly owns through repository or platform ownership mechanisms; check active requests, processes, tests, and other dependencies before stopping anything; stop unused session-owned services promptly; preserve data and verify exported evidence before source deletion; and use identity-verified repository hooks or procedures for disposal. Never prescribe Docker for projects that do not use it; never use broad pruning; and never clean another session's resources without explicit assignment and authorization.

A complete closeout has no unaccounted session-owned significant runtime resources. Report stopped or removed resources with verification, preserved evidence with destination and verification, retained resources with owner, specific purpose, and finite release or recheck trigger, and held uncertain resources with the decision needed. "Might be useful" is not a sufficient retention reason.

Never-committed-file protection is unchanged. Those files can stop worktree removal, but they do not require keeping an idle container or service running. Stopping a service is not deleting its data. The repository `worktree-remove` hook remains part of the worktree-removal path in Step 7 or post-merge retirement; do not bypass, duplicate, or weaken that hook behavior here.

## Step 7: Cleanup Workspace

**Runs for Option 1 and confirmed discards.** Options 2 and 3 always preserve the worktree. Both callers have already changed directory to the main repo root — worktree removal must run from outside the worktree — and use the `GIT_DIR`/`GIT_COMMON`/`WORKTREE_PATH` values captured in Step 2, from before that directory change.

**If `GIT_DIR == GIT_COMMON`:** Normal repo, no worktree to clean up. Done.

**If the host does not own workspace cleanup:** Run the bundled helper from the main checkout. It resolves registered worktrees by full branch ref or absolute path, routinely discards non-authoritative submodule checkout residue, and preserves consumer-owned dirty files unless destructive force was explicitly authorized:

```bash
py -3 <runtime-skill-path-for-finishing-a-development-branch>/scripts/remove_worktree.py --check "$WORKTREE_PATH"
py -3 <runtime-skill-path-for-finishing-a-development-branch>/scripts/remove_worktree.py --apply "$WORKTREE_PATH"
```

**If removal is refused** (`contains modified or untracked files`), or Step 2 listed files: the worktree holds files that exist nowhere else - uncommitted plans, notes, or scratch work. Stop cleanup here. Leave the worktree, its files, and its branch exactly as they are, and ask:

```bash
git -C "$WORKTREE_PATH" status --porcelain -uall
```

```
Merged and tested. I stopped before removing the worktree, because these files in <path> were never committed and exist nowhere else (not in git history):

<file list>

a. Commit them to <branch>, then I remove the worktree
b. Move them into <main repo root>, then I remove the worktree
c. Delete them permanently
d. Leave the worktree as it is

Which?
```

Act only on the choice they pick. No answer means (d), leave the worktree. Never pick (c), delete, for them, and never describe deleted files as recoverable.

Directories under `.superpowers/` are local scratch and mockups, not branch commits. Move them into `<main repo root>`, delete them only after explicit selection, or leave the worktree as it is; never commit or force-add (`git add -f`) them. Once both Step 2 checks print nothing, remove the worktree.

**Otherwise:** The host environment owns this workspace — leave it in place. If your platform provides a workspace-exit tool, use it.

## Quick Reference

| Option                          | Merge | Push | Keep Worktree | Resource Closeout | Cleanup Branch |
| ------------------------------- | ----- | ---- | ------------- | ----------------- | -------------- |
| 1. Merge locally                | yes   | -    | -             | yes               | yes            |
| 2. Create PR                    | -     | yes  | yes           | yes               | -              |
| 3. Keep as-is                   | -     | -    | yes           | yes               | -              |
| Discard (explicit request only) | -     | -    | -             | yes               | yes (force)    |

## Common Rationalizations

| Excuse                                                        | Reality                                                                                                                    |
| ------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| "Tests passed earlier this session"                           | Run the suite on the tree you are about to integrate. A green run only proves the tree it ran on.                          |
| "They obviously want it merged"                               | Integration is your human partner's decision. Present the menu and wait.                                                   |
| "They seem done with this feature — I'll offer to discard it" | The menu is complete as written. Discard happens only when your human partner asks for it in so many words.                |
| "'Yeah, get rid of it' counts as confirmation"                | Only the typed word `discard` authorizes deletion.                                                                         |
| "The PR is up, so the worktree is clutter now"                | PR feedback gets fixed in that worktree. It stays until the work lands, while unused session-owned services can still stop. |
| "The worktree is staying, so its containers have to stay up"  | Worktree retention and runtime-resource closeout are separate. Preserve files and data without keeping idle services running. |
| "Uncommitted files mean nothing can be cleaned up"            | The files block worktree deletion, not scoped stopping of unused session-owned services. Data deletion remains a separate decision. |
| "This resource might be useful later"                         | Retention requires an owner, specific purpose, and finite release or recheck trigger.                                      |
| "Prune everything is faster than identifying owners"          | Broad pruning can destroy another session's work. Use scoped, ownership-verified cleanup only.                              |
| "There is no worktree, so there are no session resources"     | Work in a main checkout can leave services, databases, volumes, and other runtime resources behind. Close them out too.      |
| "This other worktree looks stale — I'll clean it too"         | Clean up only worktrees under `.worktrees/` or `worktrees/`, or under the worktree directory the instructions declare. Everything else belongs to the host. |
| "Removal refused — `--force` is just finishing the cleanup"   | The refusal means files exist only in that worktree. `--force` destroys them permanently. Show your human partner and ask. |
| "I'll delete the untracked files first, so removal works without `--force`" | Same loss as `--force`. `rm`, `git clean`, and `git stash` are all deletion here. Show the list and ask. |
| "They said clean up, so that covers these files"              | They asked to clean up a worktree. They have not seen these files. Ask about the files.                  |
| "I asked, the question was skipped, so I'll use my judgment"  | A skipped question is not a yes. Keep the files, leave the worktree, ask in your final message.          |
| "They're only scratch notes"                                  | You can't know what they're worth. Only your human partner can.                                          |
| "They can be restored from git history"                       | Never-committed files are not in git history. Once deleted, they are gone.                               |
| "The merged-result failure is probably flaky"                 | A failing merged result stops everything. Branch and worktree stay put while you investigate.                              |
| "The base branch is obviously main"                           | Confirm the fork point or ask. Merging into the wrong base is expensive to undo.                                           |
| "The push was rejected — force-push will fix it"              | A rejected push means the remote moved. Investigate; force-push only on your human partner's explicit request.             |
