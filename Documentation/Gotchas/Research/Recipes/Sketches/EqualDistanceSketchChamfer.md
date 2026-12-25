# Equal-distance sketch chamfer type disconnects SOLIDWORKS

`ISketchManager.CreateChamfer` with `swSketchChamfer_DistanceEqual` ends the SOLIDWORKS process. `swSketchChamfer_DistanceDistance` with the same distance twice creates the same chamfer.

Both display dimensions then share one parameter, so a map keyed by dimension name must accept the repeat. The two distance relations already define the chamfer line. Fixing that line as well over-constrains the sketch. This was observed in SOLIDWORKS 34.4.1. See [CreateChamfer](https://help.solidworks.com/2026/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISketchManager~CreateChamfer.html).
