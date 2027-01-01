# Generated parts can lack a saved kernel body

You can expect a part that Kit generated to pass the default strict read. Earlier circle and ellipse bosses stopped with "SLDPRT contains no readable Parasolid payload" because their generated archives lack a saved kernel body.

The [strict reader](../../../Changes/Solidworks/Inspection/Model/SolidworksGeneratedConicSolids.md) now derives a solid when the shared circle or full ellipse constructor reproduces every decoded stream. A raw extraction still needs an actual kernel payload.

Read the part with `include_brep=False` for design-only inspection of other supported profiles, including sized rectangles, selected stock cuts and chamfers.
