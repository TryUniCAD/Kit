# A paused gap export can block unrelated ledger work

## Expectation

An export paused before ticket publication should let another process update
the gap ledger.

## Observed behavior

Export used one immediate SQLite transaction for compilation, archive copying,
and the optional test checkpoint. A process could hold the shared ledger write
lock for as long as it waited at the checkpoint.

## Resolution

Stage under the per-job lock, then open a fresh ledger write transaction and
recheck the evidence before publication. The synthetic process smoke checks
that a separate gap status process can update the ledger while export is
paused and that a second export of the same job still fails to acquire its lock.

See the [export staging change](../../../../Changes/Research/Working/Offline/GapRepairExportLock.md).
