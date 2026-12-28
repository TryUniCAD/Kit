# Draft children can be superseded

## Expected behavior

Correcting draft PRs should preserve consolidation work and identify the active delivery.

## Observed behavior

On 2026-12-05, smaller draft deliveries were incorporated into larger PRs during a draft-state investigation.
[PR #530](https://github.com/TryUniCAD/Kit/pull/530) contains all eight builder source heads as ancestors.
The eight originals were subsequently closed as superseded.
[PR #529](https://github.com/TryUniCAD/Kit/pull/529) combines ten lifecycle source ranges through reconciled deltas.
Its original heads are preserved separately; inclusion is recorded through source and repair receipts.
Both consolidation PRs remain open drafts.

## Workaround

Refresh the original and replacement PR states before changing an existing draft.
Verify commit ancestry or recorded source inclusion at the current replacement head.
Distinguish consolidation into an open PR, closure as superseded, and a merge into main.
Preserve superseded dispositions and outstanding qualification requirements.
Closing an original or changing its draft state does not establish acceptance of the replacement.
