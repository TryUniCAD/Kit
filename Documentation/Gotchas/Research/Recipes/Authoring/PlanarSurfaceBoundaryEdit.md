# Changing the boundary of a planar surface

A planar surface has feature data. `ISurfacePlanarFeatureData.BoundingEntities` can be read and written between `AccessSelections` and `ModifyDefinition`. For a surface built from a sketch the array holds the sketch feature, not its segments.

To offer a second boundary without adding a feature during the edit, the recipe creates both sketches before the surface. The unused sketch stays in the feature tree, so the tree is the same before and after the edit.
