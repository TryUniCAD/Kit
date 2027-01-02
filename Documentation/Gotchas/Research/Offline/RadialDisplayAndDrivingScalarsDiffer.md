# Radial display and driving scalars can differ

Two adjacent radial records can share a parameter name and the same saved
arc handle while storing different scalar values. In the retained ABRAZADERA
control, the first state stores 0.18482742898595117 m and the second stores
0.09144 m. A replay that assumes equal scalars rejects this pair.

Keep the records separate and require independent evidence for their roles.
The class-map seed used to inspect this example remains a hypothesis. The
[research record](../../../../re/solidworks/records/RadialDimensionCandidates.md)
describes the offsets and limits.
