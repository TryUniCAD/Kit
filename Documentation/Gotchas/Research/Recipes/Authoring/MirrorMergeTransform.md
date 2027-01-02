# The transform of a merged mirror

`IMirrorSolidFeatureData.Merge` can be changed through `ModifyDefinition`. The feature tree stays the same and the two bodies become one.

After the merge, the transform that SOLIDWORKS reports for the pattern body is the identity matrix. With separate bodies it is the reflection about the mirror plane. Measured on 26 December 2026 with a YZ mirror of a box. The merged box has 6 faces, with no seam at the mirror plane.

The checker therefore expects the identity for a merged result. The bounds, vertices, volume and centre of the merged body still prove the reflection.
