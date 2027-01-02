# Changing the boundary of a planar surface

A planar surface has feature data. `ISurfacePlanarFeatureData.BoundingEntities` can be read and written between `AccessSelections` and `ModifyDefinition`. For a surface built from a sketch the array holds the sketch feature, not its segments.

To offer a second boundary without adding a feature during the edit, the recipe creates both sketches before the surface. The unused sketch stays in the feature tree, so the tree is the same before and after the edit.

Keep the free corner of the second sketch away from every edge of the first. The first version used the same height for both. SOLIDWORKS snapped the corner to the upper edge, so the height was already fixed and its new dimension came out driven (`DrivenState` 1). The build then failed on 26 December 2026. The second sketch is now 30 by 12 mm.
