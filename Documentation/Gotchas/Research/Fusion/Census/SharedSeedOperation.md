# The shared rectangle check can report the wrong operation

An offset or hole that fails the rectangle check should identify the operation the reader selected.
In [the pinned replay](../../../../Changes/Ci/Testing/Refusals/OffsetHoleDiagnostics.md), four offset files and ten hole files reported a Move failure.
None contained a Move feature. The readers share the rectangle check with Move.

Supply the operation name to the [seed reader](../../../../../src/convert/adapters/Fusion/Native/Moves/CheckMoveSketch.py) for the constraint count and plane checks.
Confirm the ordered feature history before recording a new refusal. Keep the saved dimensions and constraints unchanged.
