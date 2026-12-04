# Reference capture uses the owned process moniker

## Expectation

A reference capture can require the machine to contain only its own SOLIDWORKS process.

## Actual boundary

The campaign oracle owner reported seven unrelated native sessions during implementation review.
A machine-wide process refusal would prevent the requested capture without improving the owned process boundary.
The existing attachment helper also tries the generic active application before its process-specific fallback.
An unrelated active application can therefore prevent attachment to the newly launched process.

## Workaround

The reference worker uses the exact `SolidWorks_PID_<pid>` running-object-table moniker.
It checks the launched process's executable, session, creation time, and returned application PID.
It never requests the generic active application.
The launcher records unrelated PIDs and creation times before and after each phase.
A changed unrelated inventory fails verification.
Cleanup closes or terminates only the held process and retains its exact creation-time guard.
The shared oracle mutex remains required.

Native execution of this reference worker remains unverified until the parent campaign publishes its receipts.
See the [bounded change](../../../../../Changes/Research/Capture/SolidworksReferenceGeometryBuilders.md).
