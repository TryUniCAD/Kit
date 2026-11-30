# Leave response headroom below the review budget maximum

The controlled hosted review stopped at $0.255783600 against a $0.25 threshold.
The owner accepted this overshoot, then requested a maximum of $0.30.

Native and host guards now stop at the registry target of $0.20. Admission retains
the $0.25 reservation in the one shared $8 daily ledger. Budgets above thirty cents
are rejected. No source data is removed and interrupted reviews cannot approve code.

The account CLI reports tokens at response boundaries, so this leaves headroom but
cannot guarantee an exact $0.30 ceiling. Reviews remain disabled pending merge and
a controlled hosted test of the earlier stop.

The existing shared-budget and live-process fixtures include a $0.215 response that
must trigger the new stop below the reserved limit. Twelve process cases passed
in 3.15 seconds against the final runtime edits. Remote checks and the hosted
verification remain pending.

[Live receipt](BoundedReviewContext.md#live-response-boundary-evidence) and
[response boundary gotcha](../../../Gotchas/Review/Runtime/ResponseBoundaryBudgetOvershoot.md).
