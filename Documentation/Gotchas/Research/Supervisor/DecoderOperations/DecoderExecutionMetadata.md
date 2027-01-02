# Decoder execution metadata differs across runs

## Expectation

Grouped rescans and independent rescans should report equivalent decoded content for the same source.

## Observed behavior

The parallel decoder records the actual process identifier and monotonic execution interval for each decode.
Those measurements naturally differ between executions, even when the decoded content matches.
The [candidate process failure](https://github.com/TryUniCAD/Kit/actions/runs/49334673410/job/151814205344) exposed a comparison that treated those measurements as stable content.

## Workaround

Validate each process identifier and interval independently, then compare the remaining complete result records.
Keep the measurements when assessing actual parallel overlap.
