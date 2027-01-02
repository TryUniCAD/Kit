# Resize joined stock with its finite reference axis

Use the [joined edit API](SolidworksJoinedEdits.md) with a complete [generated axis read](../../Solidworks/Inspection/Parts/Curves/GeneratedAxisReadback.md). The design keeps the two blind extrusions, their sketches, the three principal planes, both ordered selections and the finite axis. The second extrusion still owns the single solid.

## Example

The raised boss in the disclosed HingeEnvelope design ends at 12.25 mm. Extending it by 3.625 mm also extends the reference axis.

```python
from convert import open_document
from convert.api.EditJoinedPart import EditJoinedPart, PreviewJoined, ProjectJoined, RestoreJoined
from interchange.document.Models.DocumentModel import CadDocument

model = open_document("HingeEnvelope.SLDPRT", include_brep=False)
baseline = ProjectJoined(model)
plate, boss = baseline.parameters
edited = EditJoinedPart(baseline, {boss.id: 15.875})
loaded = CadDocument.from_json(edited.to_json())
preview = PreviewJoined(loaded)
axis = preview.feature_timeline[-1].definition
original = RestoreJoined(loaded)
```

The two axial coordinates on this preview are approximately 16.66875 mm and −0.79375 mm. Use `axis.StartMm` and `axis.EndMm` for the directed endpoints. Pass `Bounds` keyed by sketch ID to change either footprint in the same edit. Each value is the left, bottom, right and top coordinate in millimetres. Keep the lower left of the plate at the origin, the raised profile strictly inside and the second depth greater than the first.

## Scope

The reader validates the [existing clipped line](../../../Gotchas/Conversion/Solidworks/Readers/StockBodies/AxisDepthClipping.md) before applying changes. A stale endpoint, reordered support, different owner or modified source measurement prevents projection. A plate without the axis can still move away from the origin. Restoration requires the original encoder to reproduce the source digest. No archive bytes, endpoint snapshots for undo or solved solid are needed in the portable edit.

The preview computes the segment for a newly constructed design at the requested height. Whether SOLIDWORKS refreshes the same display extent after changing a previously saved boss remains unmeasured.

This route targets the generated Top and Right intersection on origin stock. It excludes vendor saves, general axis definitions, dependent patterns and public part emission. No native session or catalogue qualification is claimed.

A nonzero corner coordinate must remain nonzero in metres. The [underflow guard](../../../Gotchas/Conversion/Solidworks/Readers/StockBodies/JoinedCornerUnderflow.md) applies to both joined profiles before an axis or preview can use their converted coordinates.

## Evidence

Windows SDK 1c5a485d5ceedb102da8658e34678311578aa3e4 edited 32 readbacks of 16 generated axis files from 7b99aaeb5b82c65f2f5897211e5a213321f90f86. All 128 edits restored their original JSON. The 64 edits changing raised depth moved both endpoints, while the other 64 retained them. Endpoint, area, volume and centroid differences were zero on both Python runtimes. Shared candidate execution is pending. No new SOLIDWORKS session, publication or native qualification.

The [Python 3.13 records](../../../../re/solidworks/measurements/2026/AxisEditsClassic01.json) and [Python 3.14 records](../../../../re/solidworks/measurements/2026/AxisEditsModern01.json) retain the input, baseline, edit, preview and restore hashes, the absolute dimensions, owner IDs, endpoint coordinates and body measurements. Each runtime processed four designs in two input units and both read modes. The full and design-only edit and preview hashes agreed for all 64 pairs. Each result had one body, one shell, 11 faces, 12 loops, 24 edges, 16 vertices and 48 coedges.

The measurement comparison used the whole plate and only the height of the boss above the plate. The shared horizontal footprint cancels out of exposed area. Centroids use the two volumes as weights. To check the clip, compute half the absolute raised depth in metres, add five percent of that depth to obtain the half span, and apply the signed span about the halfway point before converting to millimetres. These are geometry comparisons on generated parts, independent of application acceptance.

The shared suite includes [resizing and undo](../../../../tests/Convert/Solidworks/JoinedAxisEdits/AxisResizeTests.py) and [altered source and owner refusals](../../../../tests/Convert/Solidworks/JoinedAxisEdits/AxisLimitsTests.py).
