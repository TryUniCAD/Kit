# A fixed relation on a sketch block instance is ignored

`SketchAddConstraints("sgFIXED")` with a selected block instance adds nothing and leaves the sketch under-constrained. Lock the instance angle and fix its insertion point instead. Select that point by its model coordinates as a `SKETCHPOINT`. The capture requires one added fixed relation and an unchanged position. This was observed in SOLIDWORKS 34.4.1. See [ISketchBlockInstance](https://help.solidworks.com/2026/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISketchBlockInstance.html).
