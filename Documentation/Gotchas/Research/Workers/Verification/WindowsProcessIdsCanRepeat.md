# Windows can reuse a native process identifier

## Expectation

The native verifier requires every measurement process identifier to be unique within its batch.

## Actual behavior

A long repair-verification batch completed 19 model comparisons before Windows reused PID 37676 for its twentieth model.
That PID had belonged to the second model's earlier process.
The verifier refused the reused identifier and retained a failed batch, with both controls healthy and unchanged source files.
The owned worker lifecycle and fresh reopen requests remained separate observations.
The failed batch does not establish complete acceptance.

## Workaround and evidence

Keep the verifier's guard enabled and use bounded independently bracketed batches.
The repair runner now verifies four models per batch, each with its own before and after controls.
It stops on a failed batch and preserves the original incomplete long attempt.
See the [reader repair record](../../../../Changes/Solidworks/Inspection/Parts/SolidworksSavedEditReadback.md).
