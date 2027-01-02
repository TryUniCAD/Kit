# Empty active world needs matching history

The same standalone rectangle can carry different rollback bookkeeping after
a repeat save or dimension edit. A byte fingerprint of the active payload or
one delta value cannot establish that the saved partition is empty.

Use the selected configuration's complete partition and delta frames.
Validate the only active world node and confirm that it has no body
reference. Validate the matching history before dropping the unqualified
partition diagnostic. Keep the diagnostic when a frame is missing or has
unowned trailing bytes. [Rectangle partition proof](../../../../../Changes/Research/Readers/SolidWorks/FeatureOwnership/RectanglePartitionProof.md)
