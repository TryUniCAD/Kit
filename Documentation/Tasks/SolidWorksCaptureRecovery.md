# Recover owned SOLIDWORKS catalogue captures

Use the existing [catalogue authoring command](ResearchCommandLine.md#author-new-catalogue-samples) and its native host requirements.
This guide covers fresh-process capture recovery; it does not add a command or change scheduled model inputs.

Fresh-process captures retry the first lost COM/RPC session in a new owned process, within the job's effective native attempt budget.
Unrelated runner failures and shutdown timeouts do not consume the separate RPC recovery allowance.
A repeated RPC loss rejects the job.

Captures retry a shutdown timeout only after confirming owned-process cleanup.
Inspect native logs, owner receipts and separate attempt directories under `NativeAttempts`.
Forced cleanup does not qualify a capture for decoding, and a failed attempt does not release dependent decoders.
Retain failed runs and use a fresh directory when verifying a changed worker on the same case parameters.
Recovery does not terminate an existing interactive application or restart a persistent document-reopen owner.

## Application startup

If COM reports server execution failure before a document opens, inspect
the registered application's dialog. A running license service alone does
not verify that the application can obtain a seat. Preserve the failed
control, mark the resource unavailable and release its lease. Require an
idle, licensed installation before a new attempt. Use a fresh job and
directory, then repeat both controls around the candidate run.
See the [part writer observations](../Changes/Research/Verification/SolidworksPartRequestObservations.md).

## Shared oracle contention

The catalogue launcher reports exit `73` when the shared oracle mutex is busy before application launch.
The supervisor records `waiting_application` and marks the capture resource unavailable.
It does not retry automatically or terminate the operation that holds the mutex.

Verify the native resource is available before resuming the same source revision with `--native-ready`.
Raw claim numbers remain monotonic.
Only verified, closed mutex-busy claims are excluded from the effective native failure budget.
Other application waits, RPC failures, timeouts, signals and generic errors still count normally.

Existing exhausted jobs remain exhausted.
Preserve their receipts and use a new source-bound run directory for changed workers and the same validated case parameters.
The [mutex classification change](../Changes/Research/Supervisor/Catalogue/SolidWorksBusyOracleRecovery.md) records the exact receipt checks and process verification.

See [capture recovery behavior](../Changes/Research/Supervisor/Catalogue/SolidWorksCaptureRecovery.md), [attempt accounting](../Changes/Research/Supervisor/Catalogue/SolidWorksRpcAttemptHistory.md) and [catalogue shutdown](../Changes/Research/Supervisor/Catalogue/SolidWorksCaptureShutdown.md).
The process fixture verifies controller, supervisor and owned child behavior without live COM or SOLIDWORKS.
Live Windows launcher, vendor application and native CAD acceptance remain pending.
