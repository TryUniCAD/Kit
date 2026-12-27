# Review every new pull request

## Behavior

Every new PR requests one review of its opening revision. This includes drafts and forks.
The review uses the trusted default branch and reads proposed Git objects as data.
It checks the target repository, source repository ID, head commit and live target before publication.
It never uses a contributor's merge privileges to select, score or approve a PR.
The choice of roles permitted to authorize a merge is outside the review scope.
Concrete implementation errors and security defects still count.

## Operation

Enable the reviewer as described in the [account review guide](../../../Tasks/AccountReviewer.md).
The opening event dispatches revision metadata to the protected workflow. It needs no comment, Worker or manual PR number.
Read-only admission checks the GitHub Actions actor ID and first attempt, then matches the metadata against the live PR.
The author or a repository collaborator can use a configured mention to request reassessment.
An unrelated public comment cannot start a review.
Reopening, editing, pushing and marking ready do not trigger another review.
If the head moves, use a fresh mention to assess the replacement revision.

## Limits and evidence

Drafts, conflicts and unverified revisions still prevent approval. Merge controls remain independent.
The [observed finding on PR 611](../../../Gotchas/Review/Admission/MergeAuthorityFinding.md) occurred after successful admission.
The opening workflow requires deployment on the default branch. The signed mention service requires a separate Worker deployment.
Existing PRs receive no retroactive opening event.

The local process suite passed 196 checks with simulated GitHub responses and no live account.
The [opening scenario](../../../../tests/Policy/QueuedMention/OpeningProcessTests.py) ran the actual dispatch script,
admission, queue reload, immutable Git collection and receipt selection against a fork fixture.
The [publisher scenarios](../../../../tests/Policy/ReviewPublication/ApprovalProcessTests.py) covered approval without a mention, rejection of a changed source, and blocking findings.
Nine isolated webhook scenarios also exercised signed deliveries, live comment checks and dispatch with a simulated GitHub transport.
Hosted dispatch and a live verdict on the new policy remain unverified until rollout.

The [planning register limit](../../../Gotchas/Review/Context/PlanningRegisterSize.md) surfaced during compatibility checks.
Earlier repair and verification records now live in [reviewer history](../../../Planning/Evidence/ReviewerHistory.json).
Restoring those fields under their original task IDs reproduced every value in the previous register.

The [offline catalog](../Runtime/OfflineReviewCatalog.md) removes a separate download that
stopped a reassessment on this PR before the model started.
