# Edit a circular boss on an offset plane

Use a [generated offset part](../../Solidworks/Inspection/Parts/Curves/PrincipalOffsetSolids.md) with a centred, radius-driven circle and a forward blind extrusion. Full and design-only reads support the same edits. Identify each driver by its ID because all three are named D1.

```python
from convert import open_document
from convert.api.EditPartSizes import EditPartSizes
from convert.api.PreviewPart import PreviewPart
from convert.api.SetOffsetSide import SetOffsetSide
from interchange.document.Models.DocumentModel import CadDocument

part = open_document("Generated.SLDPRT", include_brep=False)
distance, radius, depth = part.parameters
edited = EditPartSizes(part, {distance.id: 17.875, radius.id: 7.625, depth.id: 5.125})
moved = SetOffsetSide(edited, True)
restored = CadDocument.from_json(moved.to_json())
preview = PreviewPart(restored)
body, = preview.Bodies
centre = body.attributes["solidworks.body_centroid_mm"]
```

Supply any nonempty subset of positive finite lengths in millimetres. `True` puts the sketch on the negative side of the principal plane. `False` places it on the positive side. Neither changes the direction of extrusion. To undo, set the original side and restore the three original driver magnitudes.

Keep the returned editable model for further edits. It preserves the original digest, destination, epoch, positive drivers, side and [exact metre lengths](../../../Gotchas/Conversion/Solidworks/Geometry/OffsetMetreRoundTrip.md). It contains no archive payload or stale solid. On each operation Kit reconstructs the original file, checks its digest, and compares the entire original and edited projections. Edited bodies come from the current circle, carrier and extrusion. No destination is read or written.

This covers a single translated Front, Top or Right sketch plane. It does not qualify arbitrary saved models, additional supports or native publication. Dedicated measurement of each requested archive remains outstanding.

## Evidence

Windows 11 with Python 3.13.0 and zlib 1.3.1 ran the SDK at `993d3b03a7973555aef5d553f10056741f40400e`. The [receipt](../../../../re/solidworks/measurements/2026/GeneratedOffsetEdits01.json) records 36 edits of 18 generated archives covering both compression modes and both opening modes. For each edit, change the distance, radius and depth separately, select the opposite side, reopen JSON and preview the solid.

All 36 projected documents were identical after undo. All 18 original full reads matched their restored solid geometry. Against the authored cylinders the maximum relative errors were 2.56 × 10⁻¹⁶ in volume and 1.70 × 10⁻¹⁶ in area. All world centroids matched. No SOLIDWORKS session ran.

The [shared integration cases](../../../../tests/Convert/Solidworks/OffsetEdits) cover the three principal planes, both side choices, independent changes and refusals for stale bodies, forged baselines and inconsistent placements. Candidate execution is pending.
