---
name: merge
description: Finish merging requested GitHub pull requests, resolving conflicts, updating or rebasing their branches, pushing fixes, and retrying merges. Use when the user invokes /merge, $merge, or asks to finish merging specified PRs.
license: LicenseRef-PolyForm-Strict-1.0.0
---

# Merge

Treat `/merge` as a request to carry the specified PRs through to verified merges.
It authorizes repairing conflicts, committing fixes, updating or rebasing their
working branches, pushing those branches, and retrying the requested PR merges.
Creating or editing this skill does not itself execute that workflow. Use the PRs
supplied in the request or clearly identified in the current conversation; ask for
the destination only when it cannot be resolved from that context.

## Track a goal

- When an explicit user request or standing user instruction authorizes a goal,
  create one to merge the exact requested PR set, or continue an existing goal
  for that same work. This user's requested workflow includes goal tracking. Do
  not replace an unrelated active goal. If goal creation is unavailable or not
  authorized, keep the same objective and per-PR status in the current chat.
- Record each PR's repository, URL, head repository and branch, head SHA, base
  branch and SHA, dependencies, checks, and outcome. Distinguish waiting for work
  or checks, repairing, ready, merged, and blocked.
- Stay with the task while the requested PRs finish. Observe their producing
  chats or agents when known, otherwise inspect GitHub. Use bounded waits and
  report meaningful changes; do not substitute a scheduled automation for this
  run. Do not mark unfinished or blocked work complete.

## Prepare and delegate

- Inspect current instructions, worktrees, remotes, and user-owned state. Use the
  connected GitHub tools where sufficient; use authenticated `gh` and Git for
  operations they cannot perform. Verify the actual repository and PR metadata
  instead of assuming a remote, branch name, or merge method.
- With multiple PRs, temporarily use available subagents for independent
  preparation, conflict fixes, and verification. Keep the parent as coordinator
  and sole merger. Respect the runtime's concurrency limit; do not change global
  agent settings. Serialize dependent or overlapping repairs when necessary.
- Give each repository-changing agent its own isolated worktree and unique
  non-protected local branch from the verified PR head, never the user's checkout
  or another agent's branch. Specify its PR, push destination, scope, required
  checks, and expected handoff: commit, pushed head SHA, verification, and blockers.
- Repair the existing requested PR; do not create duplicate PRs. For this workflow,
  the existing PR is the agent's handoff artifact. This explicit request overrides
  a local default to open a separate draft PR or stop after delegation. Agents
  must not merge PRs themselves. Release temporary agents when their work ends;
  preserve commits and never delete user-owned worktrees or refs.
- If delegation is unavailable, perform the same work sequentially. Keep isolated
  checkouts for repairs so unrelated dirty files never need stashing or discarding.

## Repair and update branches

- Refresh the PR state first. Verify already-merged PRs and skip them. Do not reopen
  closed unmerged PRs or select replacement PRs without direction. Do not race a
  producing agent still writing the same branch; coordinate ownership first.
- Fetch the exact base and PR head without updating a local protected branch.
  Record the fetched SHAs and retain a backup ref before rewriting history.
  Reconcile all fetched remote commits; never overwrite unseen changes.
- Update branches that conflict, require a newer base, or depend on a PR just
  merged. Prefer merging the latest base into the PR branch when history rewrites
  are unnecessary; rebase when requested or required by the repository's merge
  policy. A merely behind branch does not always need rewriting.
- Resolve conflicts by understanding both changes and preserving their intended
  behavior. Remove conflict markers, not features, tests, or unrelated work. Avoid
  blanket ours/theirs resolution. Regenerate derived files and lockfiles with
  their owning tools when appropriate. Ask only when incompatible product intent
  cannot be resolved from the code, tests, and task context.
- Format changed files, inspect the complete resulting diff, and run focused
  repository checks. Fix failures caused by the repair. Diagnose unrelated or
  infrastructure failures without disabling checks or broadening the assignment.
- Stage only task files and commit repairs on the non-protected working branch
  using a short category-prefixed `git commit -m` message. Keep the exact staging
  and commit commands for the final report. Respect any explicit no-commit request.
  Rebase resolutions already incorporated into rewritten commits need no extra
  empty commit.
- Push explicitly to the verified head repository and head branch of the existing
  PR. Use a normal push for a fast-forward. If an authorized rebase rewrites
  published history, use only
  `--force-with-lease=refs/heads/<head-branch>:<recorded-remote-head-sha>`.
  Never use plain force. If the lease fails, inspect and integrate the new remote
  work before any new attempt; never just refresh the lease to overwrite it.
- Verify GitHub's head SHA matches the pushed result and wait for checks on that
  exact revision. Recheck readiness after every push; old successful checks do not
  validate a new head.

## Merge and verify

- Merge serially in dependency order, otherwise in the user's supplied order.
  Immediately before each merge, refresh the head and base, conflict status,
  required checks, draft state, and review requirements. Respect protection rules
  and use the repository's configured merge method without an admin bypass.
- Use the expected head SHA when the merge API supports it. If the head changed,
  validate the new revision rather than merging unchecked work. If the base moved
  or conflicts reappeared, return to branch repair, push, and check the result.
- An explicit request to merge the selected PRs authorizes the hosting service's
  normal PR merge into their configured bases, including a protected base. It
  takes precedence over conflicting skill guidance to leave that requested PR
  merge to the user; a skill by itself grants no such override. Never
  directly commit, push, pull, reset, or rebase onto a protected branch. This
  authorization does not override higher-priority policy or an approval rejection.
- Verify each PR is actually marked merged and record its merge commit and base.
  Enabling auto-merge or joining a queue is pending work, not completion. Refresh
  remaining PRs after each merge because their base and conflict status can change.
- Continue while checks, producers, repairs, or merges make progress. After three
  attempts at the same failure with no new evidence or changed state, stop that
  PR's mutation retries and report the concrete blocker. Waiting for a genuinely
  running check is not a failed mutation attempt. Continue independent PRs.
  Missing permissions, rejected approvals, required human reviews, and unresolved
  intent require a clear handoff; never bypass them. Apply the goal tool's own
  rules before assigning a blocked status.
- Mark the goal complete only after every requested PR is verified merged. Report
  concise per-PR results and any remaining blockers, along with the exact
  `git add` and `git commit -m` commands actually run when repairs created commits.
