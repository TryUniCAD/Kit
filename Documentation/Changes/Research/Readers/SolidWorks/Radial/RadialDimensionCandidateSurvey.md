# SOLIDWORKS radial dimension candidate survey

Offline research scripts compare retained one-handle distance rows with
counted arc candidates, try a conditional archive-allocation replay, and
check an independent retained loader trace. Run
them as described in the [research record](../../../../../../re/solidworks/records/RadialDimensionCandidates.md).
The scripts use the existing pinned corpus reader and verify retained document
hashes. They do not execute a CAD application.

At revision `750c714b32e5476aa2367f84e2f77034e17664e3`, the surveys reported
198 geometric candidates, 16 unavailable group boundaries, and a conditional
class-tag match for 128 rows in 23 streams. Both processes exited successfully.
Independent version-14000 traces confirm class identities for four type-15 rows
in two sources. Versioned serializer evidence supports the shorter base header,
but the general class seeds remain hypotheses, not a basis for a production
decoder rule or native acceptance.
