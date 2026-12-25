# Ten concurrent reviews

The [review workflow](../../../../.github/workflows/AccountReview.yml) can run ten assessments at once using ten independent logins.
The repository variable `ACCOUNT_REVIEW_CAPACITY` selects the pool size. Merging this change leaves that variable under operator control.

## Rollout

1. Keep the dedicated single login available. Follow the [account setup guide](../../../Tasks/AccountReviewer.md) for ten separate sign-ins, one for each protected environment secret from `CODEX_AUTH_JSON_01` through `CODEX_AUTH_JSON_10`. Never reuse a rotating session.
2. Verify each sign-in with a successful model response before enabling the pool. Check the [failure evidence](../../../Gotchas/Review/Runtime/Diagnostics/SlotReadiness.md) if an earlier session failed. A secret update timestamp alone is insufficient.
3. Set `ACCOUNT_REVIEW_CAPACITY` to `10`. Consecutive workflow run numbers cycle through the ten locks. Each job persists the refreshed login to its own slot before releasing that lock.
4. Compare the start and end times of the protected review jobs on separate requests. Verify their published revisions, assessments and persistence. Concurrent admission jobs alone do not prove concurrent reviews.
5. To recover, set the variable to `1`. Allow jobs already assigned to numbered slots to finish before replacing a login, so an older job cannot overwrite it.

Admission, reactions and accounting use a sparse checkout of the trusted review scripts and policy. The assessment job retains its full checkout.
Reservations and settlements still share one lock and the same daily limit. Each scoped request retains one model attempt.
Slots queue independently, so busy slots, available hosted runners and shared account limits can reduce parallelism.

## Verification

On [the earlier single-slot run](https://github.com/TryUniCAD/Kit/actions/runs/51789993971), the reservation job finished at 13:09:59 UTC and the protected job started at 13:15:43 UTC.
Checkout occupied 22 of 32 seconds in the reservation job and 23 of 31 seconds in settlement.

On [7dc70e67](https://github.com/TryUniCAD/Kit/commit/7dc70e67e49ef11a2af222b4d4397afc9362d9c8), eighteen isolated process and workflow checks and the planning compatibility check passed. They exercised three rotations of ten slots, the single-login recovery path, the fifteen-slot limit, shared accounting and simulated review outcomes.
With only the two trusted checkout directories available, the metadata job imports succeeded and ten concurrent selectors returned ten distinct bindings and locks.
The workflow checks for an assessment after publication. An unscored result remains visible on the PR and fails the workflow without a duplicate failure report. A scored request for changes remains a successful assessment.

## Live rollout on 2026-12-25

The operator verified ten fresh independent logins with tool-free model calls. All ten processes overlapped for 3.69 seconds.
At 13:22:45 UTC the operator confirmed a capacity of ten on [main at c987608c](https://github.com/TryUniCAD/Kit/commit/c987608ce0323c24e62552434e93b109dfd39fe1).
Three admission jobs read that value. Their protected review jobs started at [13:24:19](https://github.com/TryUniCAD/Kit/actions/runs/51791764277/job/160114984761), [13:24:44](https://github.com/TryUniCAD/Kit/actions/runs/51791775066/job/160115148071) and [13:25:09 UTC](https://github.com/TryUniCAD/Kit/actions/runs/51791839492/job/160115309842).
All three were running together at 13:25:29 UTC. The first two protected jobs overlapped for 101 seconds. Both saved their logins and published scored approvals on [PR 782](https://github.com/TryUniCAD/Kit/pull/782#pullrequestreview-6508044102) and [PR 589](https://github.com/TryUniCAD/Kit/pull/589#pullrequestreview-6508047805).
These runs used the existing workflow. They establish parallel hosted jobs. The model steps ran at different times. Ten-way hosted concurrency and the effect of sparse checkout remain unmeasured.

## Planning evidence

The [planning snapshot](../../../Planning/PullRequests.json) keeps previous observations for closed deliveries in [delivery history](../../../Planning/Evidence/DeliveryHistory.json), keyed by PR number.
The [task register](../../../Planning/Links.json) links earlier verification notes in [reviewer history](../../../Planning/Evidence/ReviewerHistory.json).
This keeps both inputs within the [planning reader limit](../../../Gotchas/Review/Context/PlanningRegisterSize.md).

On [4abc3e59](https://github.com/TryUniCAD/Kit/commit/4abc3e59ccba2221685cafcff1cd32edb587af75) the PR checks and [review](https://github.com/TryUniCAD/Kit/pull/786#pullrequestreview-6508100122) passed.
Two candidates timed out during Linux test setup. The [checkout repair](../../Ci/Testing/BoundedShardCheckout.md) keeps the full suite and the reviewer’s single attempt intact.
