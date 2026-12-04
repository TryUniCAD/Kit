# Reference exceptions skipped success-only collection

## Expectation

The explicit garbage-collection calls after `ReferenceOwner.Run` would assist
native shutdown regardless of the capture result.

## Actual control flow

At source `0153f4d4cf9bdbab4be3dd10ef8d44d6348d3f2f`, the calls were inside
the successful `try` path. A center-of-mass readback exception skipped them.
The C# owner requested normal exit, but the process survived the bounded wait
and required forced owned cleanup. This does not prove that skipped collection
caused the delayed exit.

## Workaround

The [bounded repair](../../../../../Changes/Research/Capture/SolidworksReferenceFailureFinalization.md)
moves the same calls into `finally`, records their completion or failure, and
preserves the original native exception. It retains all process-ownership,
cleanup, inventory, mutex and source-integrity checks. A parser audit establishes
the new control flow; fresh controlled native evidence must establish its actual
cleanup behavior. Do not retry the failed recipe merely because syntax passes.
