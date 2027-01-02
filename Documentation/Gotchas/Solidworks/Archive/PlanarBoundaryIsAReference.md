# The boundary of a planar surface is a reference

`moPlanarSurface_c` has no number for the boundary choice. When another sketch is selected, only the parent list (`f60`) changes, and it names the sketch by its object id.

The `boundary_choice` control of the `surface-planar` recipe is a position in a list inside the capture program. A reader cannot publish it as a number without knowing that list.

See the [change record](../../../Changes/Solidworks/Archive/Features/SavedFeatureChoices.md) for the evidence and limits.
