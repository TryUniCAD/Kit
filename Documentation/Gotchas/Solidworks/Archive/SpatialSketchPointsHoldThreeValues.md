# Points of a 3D sketch hold three values

A point in a `mo3DProfileFeature_c` sketch stores x, y and z. A point in a planar sketch stores x and y. Bit 16 of the point flags is clear for a spatial point, and the record is 8 bytes longer.

A 3D sketch can also hold curves that SOLIDWORKS does not list. A line with bit 1 set in its state field is a hidden helper. An `sg3DPlane` is a reference plane, not a drawn curve. A sketch drawn on a face can anchor to `moCompFace_c` where other sketches name a sketch entity.

See the [change record](../../../Changes/Solidworks/Archive/Features/SavedSketchShapes.md) for the evidence and limits.
