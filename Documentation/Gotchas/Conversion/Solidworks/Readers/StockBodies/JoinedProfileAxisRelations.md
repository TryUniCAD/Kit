# A constrained stock rectangle is not a free line loop

The geometry looks like an ordinary four-line prism sketch. Its native lines each own one axis relation, so the unconstrained loop reader refuses the original record. Clearing all dimensions up front would lose which line each handle constrained.

[Check all four relations](../../../../../../src/convert/adapters/solidworks/Core/TypedResolved/Joined/Stock/ReadJoinLoop.py), including their order, horizontal and vertical types and owner indices. Supply a separate geometry view to the line reader. Keep the original graph intact for comparison with the regenerated complete streams. Both [Windows reads](../../../../../../re/solidworks/measurements/2026/GeneratedJoinedSolidsClassic01.json) preserve those relations on both sketches in each design.
