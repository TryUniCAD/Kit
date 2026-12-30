# A gap claim can occupy a slot without a session

## Expectation

A gap wake can use its session rows to find all attempts that need recovery.

## Observed behavior

An already committed claim with no session occupies ledger capacity until its
lease expires. The normal gap wake writes the claim and session in a single
SQLite transaction. A killed writer before the insert therefore rolls back
the claim. A process smoke reproduced the missing-session state by committing
the claim separately in a private store.

## Recovery

Keep the claim and session insert in the same transaction. During recovery,
hold only running claims for matching registered gap jobs under the reserved
`gap-progress` worker name. Preserve the attempt receipt and release the
ledger slot. A missing session provides no PID or process creation time to
verify, so recovery sends no signal.

See the [change and process evidence](../../../../Changes/Research/Working/Offline/GapClaimRecovery.md).
