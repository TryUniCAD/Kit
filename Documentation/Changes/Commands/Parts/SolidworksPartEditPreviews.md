# Preview a generated part after a dimension edit

Use [PreviewPart](../../../../src/convert/api/PreviewPart.py) on the editable JSON exported by the [generated part SDK](SolidworksGeneratedPartSdk.md). A preview returns a validated boundary representation and the design bodies in projection order. Each body identifies its final feature and reports topology counts, bounds, volume in cubic millimetres, area in square millimetres and a centroid in millimetres. Generated sweeps also report mass in kilograms.

For a generated quarter-arc sweep, increase the section diameter and leave the path radius and density alone.

```python
from convert import open_document
from convert.api.EditPartSizes import EditPartSizes
from convert.api.PreviewPart import PreviewPart

model = open_document("Sweep.json")
section = model.sketches[0].parameter_ids[0]
diameter = next(p.value.value for p in model.parameters if p.id == section)
edited = EditPartSizes(model, {section: diameter * 1.1})
preview = PreviewPart(edited)
print(len(preview.Model.faces))
for body in preview.Bodies:
    print(body.id, body.topology.volume, body.topology.surface_area)
    print(body.attributes["solidworks.body_centroid_mm"])
```

The [preview implementation](../../../../src/convert/Commands/Qualified/PartGeometry.py) regenerates the original archive in memory using the classic or quick encoder and checks the full source projection. It uses the edited feature plan to build the solids directly. The original model and its editable projection retain their previous state. No file path from the projection is opened. A stale dependency, unrecognized source or unsupported plan fails inspection.

The scope includes generated line-loop bosses, circle and full ellipse bosses, sized rectangles with independent or half-width depth, distance chamfers, selected circular through cuts, inward open shells and quarter-arc circular sweeps. For two stocks the projection lists the untouched body first. Match each solid by its design body ID. The strict reader still requires full source evidence before recovering generated geometry.

A preview describes the planned geometry only. It returns neither a document nor a measurement and cannot grant write permission. Native publication still requires exact round-trip agreement with an independently measured output. In particular a preview can accept a new length even when a native round trip would change a low bit. See [display and projected dimensions](../../../Gotchas/Conversion/Solidworks/Archive/Configuration/ProjectedDimensionsDifferFromDisplay.md).

## Evidence

Windows 11 with CPython 3.13.0 at [`f1f20475d3ab`](https://github.com/TryUniCAD/Kit/commit/f1f20475d3ab4b88a226f92382f18df6609d475e) produced the [offline edit records](../../../../re/solidworks/measurements/2026/GeneratedEditPreviews01.json). The inputs were the 47 [pending file digests](../../../../re/solidworks/measurements/2026/PartWriterRequests.json) prepared at `d4559065caba662ad41649429f85d03906f213bd`. These cover 30 designs in eight groups. The research process opened each input in design-only mode and made an internal projection for inspection. Public export still requires a source measurement.

For each independent millimetre driver the process applied 1.1 times its [planned value](../../../../re/tooling/sw2026/RunPartRequests.py), serialized the editable JSON, reopened it and called the public preview. All 94 changes returned geometry for 104 body instances in total. The largest relative volume difference against the preparation calculation was below `7e-16`. Restoring each projected length reproduced the original projection text exactly. These comparisons use the same design inputs as the writer. They establish no new SOLIDWORKS observations, general format qualification or saved edits.

The [integration cases](../../../../tests/Convert/Solidworks/PartConversion/Preview) use the shared candidate suite. Candidate execution and licensed verification remain open.
