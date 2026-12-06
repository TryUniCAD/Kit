# A nested finally cannot use a bare rethrow

## Expected behavior

First-phase cleanup retains secondary diagnostics while the original failure remains the propagated exception.

## Observed behavior

A bare `throw;` inside a finally nested in the original catch does not compile.
The complete installed-interop compiler rejected all four mirror and draft checks before any CAD startup.

## Workaround and evidence

Capture the original exception with `ExceptionDispatchInfo` and call `Throw` from the owner finally.
Keep the owner's catch rethrow as its fallback.
The cleanup helper records secondary failures and rethrows them to the owning phase.
The owner finally restores the original exception and stack even when cleanup or diagnostic output fails.

The corrected complete capture passed four compile-only process checks in 9.16 seconds.
No new native failure-path measurement is claimed.
The [initial compiler report](../../../../../../re/automation/Acceptance/CatalogueBuilderIntegration/InitialRepairCompilerReport.xml) preserves the syntax failure.
See the [integration change](../../../../../Changes/Research/Builders/CatalogueBuilderIntegration.md#current-head-c-analysis-repair).
