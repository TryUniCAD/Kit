# Park SOLIDWORKS captures while the shared oracle is busy

The catalogue launcher now reports exit `73` when it cannot acquire `Local\KitResearchControllerOracle` before native application launch.
`RunSolidPhase` propagates this reserved outcome through `SolidRecovery`.
The supervisor maps it to `waiting_application` only for SOLIDWORKS catalogue captures with one declared resource.
The controller marks that resource unavailable and requires an explicit availability update before another claim.

Raw claim numbers and historical attempts remain unchanged.
Effective exhaustion accounting excludes only verified closed mutex-busy claims for a capacity-one SOLIDWORKS capture resource.
The accounting checks content hashes, controller receipt identity, generation, fingerprint, source and rule versions, definition hash and runner receipt.
The runner receipt must record exit `73`, the exact job, kind and attempt, no signal, no stop reason and no orphan.
The result must contain no runner output and the exact supervisor busy reason.
A generic `waiting_application` result does not receive this exclusion.
RPC recovery, timeout handling and other runner kinds retain their existing policy.

Six historical campaign attempts refused the mutex before saving an archive.
Those attempts used the previous generic failure path and remain exhausted.
Their [preserved receipt index](../../../../../re/CadCampaign20261204/SolidWorksResume/HistoricalRefusalIndex.json) identifies the original source revision and hashes.
No existing ledger or attempt budget was reset.

Use the [capture recovery guide](../../../../Tasks/SolidWorksCaptureRecovery.md#shared-oracle-contention).
A changed worker requires a new source-bound run and unused output directory.
This change does not establish CAD decoding, geometry correctness, native acceptance or feature completion.

## Verification

The maintained process scenarios run real controller and supervisor subprocesses and a real owned child in place of Windows PowerShell.
They exercise three consecutive busy claims with one native failure allowance, explicit resource release, subsequent success or generic failure, and an unrelated runner returning `73`.
The existing recovery scenario covers RPC history, shutdown timeout and owned child termination.
The [process receipt](../../../../../re/CadCampaign20261204/SolidWorksResume/BusyOracleRepair/ProcessChecks.json) records the command, source hashes and outcome.
Actual Windows PowerShell mutex classification remains unverified until the root executes the changed source on the licensed desktop.
No CAD process or historical campaign ledger was used by these process checks.
