# Normal pull request handoffs

## Behavior

The canonical agent skill now places the normal PR state rule before the delivery workflow.
Agents open normal PRs for ordinary and delegated deliveries unless the user explicitly requests a draft.
The standards index links this rule directly.

Pending checks, dependencies, qualification evidence, and missing merge authorization remain outstanding gates.
These gates do not require draft state.
Ready-for-review status does not establish approval, passing CI, acceptance, or merge authorization.

## Usage and limits

Follow the [canonical rule](../../../.agents/skills/standard-pr-practice/SKILL.md#normal-pull-request-state) when opening a PR.
Before correcting an existing draft, check whether a larger delivery incorporates its changes.
Preserve superseded dispositions and identify the active delivery.
For a requested correction of an active delivery, mark it ready and verify its state.
Preserve all outstanding requirements in the PR description.

The historical portable and Kiro sources remain unchanged for provenance verification.
Their draft-handoff instructions are overridden; their worktree isolation requirements remain active.
See the [preserved instruction gotcha](../../Gotchas/Git/PreservedDraftHandoffInstructions.md).

## Verification

Task `NormalPrHandoffs` is owned by Stephen316 and Codex `/root` on `codex/normal-pr-handoffs`.
Its claim is recorded in `Documentation/Planning/Links.json` and the organization project.
The guidance delivery is [PR #531](https://github.com/TryUniCAD/Kit/pull/531).
The project reports native In Progress, the responsible assignee, Agent, and Local Codex runner.
No native oracle, feature qualification, or schedule change is part of this task.
The exit requires verified non-draft states, this guidance correction, current-head CI, and configured approval.

On 2026-12-05, the authenticated GitHub CLI successfully marked nine requested PRs ready for review:
#498, #506, #509, #511, #512, #517, #518, #520, and #521.
No merge or queue enrollment was requested.

The source inspection confirmed that the historical worktree documents contain draft-handoff steps.
The correction changes the canonical skill and its precedence index without changing the historical payloads.
All nine states were read back as non-draft.
The three descriptions that retained draft wording were corrected without removing outstanding gates.
Subsequent inspection verified all eight builder source heads as ancestors of [PR #530](https://github.com/TryUniCAD/Kit/pull/530).
Its ten key implementations and 61 historical evidence files match their recorded hashes.
The eight builder originals were then observed closed as superseded; this task did not close them.
[PR #529](https://github.com/TryUniCAD/Kit/pull/529) consolidates ten lifecycle source ranges.
All 55 final source hashes match its recorded union and repair receipts.
Both replacement PRs remain open drafts, outside this task's original nine state transitions.
Their inclusion does not establish a merge into main or acceptance of the combined revisions.
See [superseded draft children](../../Gotchas/Git/DraftChildrenCanBeSuperseded.md).
Prettier 3.6.2 and whitespace checks passed.
The existing planning generator rebuilt 19 views and its freshness check passed with Python 3.14.6 in UTF-8 mode.
The initial hosted generated-budget check failed because the new claim exceeded the reviewer input limit.
Its summary now links this complete record; the formatted planning source is 159950 bytes.
The [input-budget gotcha](../../Gotchas/Ci/Testing/PlanningClaimInputBudget.md) retains the original failure and correction.
Remote CI, configured approval, and merge-group acceptance remain separate gates.
