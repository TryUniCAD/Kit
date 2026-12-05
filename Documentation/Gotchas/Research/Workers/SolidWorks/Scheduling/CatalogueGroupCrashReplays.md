# A desktop crash can replay completed catalogue groups

## Expectation

A native infrastructure failure in one desktop group should preserve completed independent groups and retry only the failed phase after confirmed process exit.

## Observed behavior

The original desktop scheduler propagated its first pool iterator exception to the enclosing twelve-case capture. The outer controller retried the whole capture, including successful groups. In the parent-owned CD5 sample at source `367e5f2000cc506ac3871aab7e569337c2f74e9e`, ten fresh groups completed before the offset-start author exited with code 1 and RPC-unavailable error `0x800706BA` before its baseline save. The failed attempt took 527.804 seconds. This is failure evidence, not native qualification.

A verifier can also leave partial edits, variants and receipts. Reusing these paths can collide with exclusive saves. Replacing a modified baseline with old bytes would conceal the failure and invalidate the source evidence.

## Workaround

Use [bounded group recovery](../../../../../Changes/Research/Supervisor/Catalogue/CatalogueGroupRecovery.md). Keep native session folders and archive partial group outputs. Preserve unchanged first-phase hashes for a verifier retry. Recapture the affected group when its baseline changed; never restore captured bytes. Unknown process exits block additional launches. Require the existing full native verification after recovery.
