# Document cleanup can replace a native build failure

## Expectation

A failed native build reports the operation that failed.

## Observed behavior

CF3 PID 15452 exited after healthy before-controls.
The archived baseline-authoring receipt reports RPC `0x800706BA` at `GetPathName`, then `Close`, then `BuildProgram`.
The builder caught an earlier exception and called `Close` before its bare rethrow.
The cleanup exception replaced that earlier exception.
The units wrapper and legacy builder had the same catch pattern.

## Workaround

Keep the original exception when a build-error cleanup also fails.
Read `failure` and `document_cleanup_failures` separately in the timing receipt.
Retain the worker log and held-process exit receipt.
The failed cleanup does not identify the initial native API failure.
The [hashed diagnosis](../../../../../../re/automation/Acceptance/CfThreeNativeFailure/Diagnosis.md) records the immutable source and captures.
The [change entry](../../../../../Changes/Research/Encoder/Desktop/SolidWorksBuildFailurePreservation.md) records verification limits.
