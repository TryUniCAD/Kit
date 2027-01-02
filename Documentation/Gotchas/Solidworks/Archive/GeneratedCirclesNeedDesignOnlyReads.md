# Generated circle and ellipse bosses need a design-only read

You can expect a part that Kit generated to pass the default strict read. A line-loop boss does. A boss with a circle, an ellipse or sketch sizes does not.

A generated part has no saved Parasolid body. The reader calculates a solid only for a plain loop of straight lines.
For the other parts, the default strict read stops with "SLDPRT contains no readable Parasolid payload".

Read the part with `include_brep=False`. The sketch, its sizes and the depth are then correct.
