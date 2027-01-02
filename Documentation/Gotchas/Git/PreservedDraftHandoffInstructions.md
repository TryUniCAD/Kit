# Preserved draft handoff instructions

## Expected behavior

The repository workflow requires normal PRs unless the user explicitly requests a draft.
Pending verification or missing merge authorization does not require draft state.

## Observed behavior

The preserved portable and Kiro worktree documents still instruct delegated agents to finish with draft PRs.
The standards index already overrides those steps, but reading the preserved document alone exposes the obsolete instruction.

On 2026-12-05, nine open PRs authored by Stephen316 were drafts without recorded draft-state transitions.
Several descriptions explicitly retained draft state while reporting pending verification or review.
For example, see [PR #498](https://github.com/TryUniCAD/Kit/pull/498) and [PR #512](https://github.com/TryUniCAD/Kit/pull/512).
These observations do not prove which instruction each agent followed.

## Workaround

Apply the [canonical normal PR state rule](../../../.agents/skills/standard-pr-practice/SKILL.md#normal-pull-request-state)
and the [standards precedence](../../../.agents/skills/standard-pr-practice/references/Standards/Index.md#precedence-and-path-resolution).
Keep the historical payloads intact for provenance checks.
Retain all outstanding gates when correcting draft state at the user's request.
Read back the resulting PR state; ready-for-review status does not establish merge readiness.
