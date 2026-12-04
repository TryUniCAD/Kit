# Shared oracle contention can exhaust capture attempts

## Expectation

A capture blocked by another operation should wait for the exclusive oracle resource without using a native failure allowance.

## Observed behavior

The old catalogue launcher threw a generic exception when `Local\KitResearchControllerOracle` was occupied.
The phase wrapper propagated a generic failure.
The supervisor retried it until the controller exhausted the capture budget.
Six historical attempts saved no native archives and exhausted two campaign batches containing 24 cases.
The [historical refusal index](../../../../../../re/CadCampaign20261204/SolidWorksResume/HistoricalRefusalIndex.json) preserves their source revision and stderr hashes.

## Workaround

The [busy-oracle change](../../../../../Changes/Research/Supervisor/Catalogue/SolidWorksBusyOracleRecovery.md) uses reserved exit `73` for pre-launch mutex refusal.
It parks the resource until its owner verifies availability.
Exact verified busy receipts remain in history but do not use the effective native failure allowance.
Other failures continue to count.

Retain exhausted runs unchanged.
Use a new source-bound run after a worker repair.
Do not reset old budgets, force the mutex, terminate an unrelated operation or infer native correctness from a busy outcome.
See the [capture recovery guide](../../../../../Tasks/SolidWorksCaptureRecovery.md#shared-oracle-contention).
