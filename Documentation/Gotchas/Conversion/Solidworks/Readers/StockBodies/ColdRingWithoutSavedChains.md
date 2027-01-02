# A fresh ring sketch has no saved contour chains

The saved annular reader matches each circle to a member of the
[profile chain array](../../../../../../re/solidworks/WriterResearch/AnnularBoss/ContourChains.md).
Applying that prerequisite to the fresh generated profile loses both loops.
Its initial chain array is empty. The actual arc handles, common fixed
point and radial value slots are present.

Use the generated path only for the cold part graph. Follow the point
and driver identities, require the extrusion to reference that profile,
then reproduce every logical stream in order. The generated writer
requires the inner loop first even though it allocates the outer driver
first. Keep the saved archive checks separate. Empty caches alone do
not establish which contours were selected.

[Readback measurements](../../../../../../re/solidworks/measurements/2026/GeneratedRingReadClassic01.json)
and [conflicting keywords](../../../../../../tests/Convert/Solidworks/RingRead/RingReadTests.py)
cover the two different evidence paths.
