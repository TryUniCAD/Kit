# Circle center to line distances

SW-AUTO-PIPELINE extends the SDK in #703. Read a pinned part through the
research reader. For supported driving distances, the first constraint
reference names the circle and its center. The second names a line.
The short two-operand layout requires a stream-local line handle, counted
line and circle arrays, one matching driving diameter and geometric agreement
with both measurements. Unsupported layouts remain outside this rule.

[Replay evidence](../../../../../re/automation/Acceptance/RadialSource/CenterDistances.json)
compares all 3,214 constraints in 58 parts with the prior SDK. Only 25
previously empty reference pairs changed. The reader process verified eight
equal distances. Five altered records failed to acquire references. The
paired job retained exit 3 with 372 unresolved entries. See the
[operand caveat](../../../../Gotchas/Research/Offline/CenterDistanceOperands.md).
This evidence does not establish solver behavior or native conversion.
