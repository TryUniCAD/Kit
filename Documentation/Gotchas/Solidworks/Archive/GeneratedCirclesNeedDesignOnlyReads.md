# Generated parts can lack a saved kernel body

You can expect a part that Kit generated to pass the default strict read. Earlier circle and ellipse bosses stopped with "SLDPRT contains no readable Parasolid payload" because their generated archives lack a saved kernel body.

The [strict reader](../../../Changes/Solidworks/Inspection/Model/SolidworksGeneratedConicSolids.md) now derives a solid when the shared circle or full ellipse constructor reproduces every decoded stream. A raw extraction still needs an actual kernel payload.

The same stream check now covers [sized rectangles and single-edge distance chamfers](../../../Changes/Solidworks/Inspection/Model/SolidworksGeneratedBlockSolids.md). It also covers [selected two-stock cuts](../../../Changes/Solidworks/Inspection/Model/SolidworksGeneratedCutSolids.md). Use `include_brep=False` for design-only inspection.
