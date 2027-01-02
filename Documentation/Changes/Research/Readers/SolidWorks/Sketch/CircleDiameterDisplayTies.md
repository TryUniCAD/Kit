# Standalone SOLIDWORKS circle diameter display ties

The public reader corroborates the exact stored circle diameter with the saved
metric display precision. At a positive decimal midpoint, the displayed
diameter rounds up. The reader keeps the saved scalar and its own provenance
after the closed, body-free profile passes its existing ownership checks.

Six retained baseline and YZ archives from Run17 and Run29 restored their
closed profile, empty body roster, scene and exact driving diameter. The
independently reopened native values were 38.085 mm and 124.395 mm. Their
keyword labels were 38.09 and 124.4 at a precision of two decimal places.
The public integration regression checks both the rounded-up label and a
conflicting rounded-down label on an edited P02 archive.

All 2,040 independent checks across the two 60-archive batches passed.
All 59 public circle integration cases passed.
[Source and readback pins](../../../../../../re/solidworks/records/CircleDisplayTies.json)

The evidence covers reader fields on a bounded standalone profile. Full
native conversion qualification remains open.

The circle task remains In Progress. Stephen316 / Codex owns this follow-up
on `codex/circle-diameter-display-ties`. It depends on the standalone
scene reader in [PR #623](https://github.com/TryUniCAD/Kit/pull/623)
and on the two native reopen receipts. Exit requires retained comparisons,
the conflicting label control, current CI and configured approval.
