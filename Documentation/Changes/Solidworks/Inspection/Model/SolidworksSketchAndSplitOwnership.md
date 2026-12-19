# SOLIDWORKS sketch and split ownership

The offline part reader preserves open sketch lines when their endpoints
coincide with the corners of a rectangle. A set of saved sides that does
not close is insufficient evidence for a rectangular profile.

The reader also resolves the trim plane of a supported Split record.
It checks the plane-reference wrapper against the stored split-surface
references and the decoded plane roster. The original body input remains
available alongside the trim plane in the feature timeline.

The registry replay reads both changes through the normal part reader.
Across the four captured roles per recipe, the 12 linked-dimension files
retain exactly two native lines each and the 12 split files retain both
native parents. Their driving scalar controls still qualify on the
existing training and held-out files.

See the [format evidence](../../../../../re/solidworks/records/OpenRectangleAndSplitPlaneOwnership.md)
for the supported records and the scope of the comparison.
