# Writer reopen observation order

## Expectation

The before and after controls establish that the candidate observation ran between two healthy controls.

## Actual behavior

Distinct process identities and clean exits do not establish when the observations ran.
The [initial reopen handoff review](https://github.com/TryUniCAD/Kit/pull/860#discussion_r5063498172) found that an early `ControlAfter` could pass those checks.

## Workaround

Run the phases in the [documented order](../../../Reference/Research/Writers/CodecWriterQualification.md#prepare-a-fresh-candidate-reopen-offline).
Wait for each owned process to exit before starting the next phase.
The handoff checks the recorded Windows process times and holds the request if the phases overlap or run out of order.
