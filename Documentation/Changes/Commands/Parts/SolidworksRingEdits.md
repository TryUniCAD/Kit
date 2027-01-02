# Change the bore, wall and blind depth of a generated ring

`convert.api.EditRingPart` accepts a complete SDK read of a [generated ring](../../Solidworks/Inspection/Parts/Curves/GeneratedRingSolids.md). The same calls work from a design-only read and from the editable projection after a JSON round trip.

```python
from convert import open_document
from convert.api.EditRingPart import EditRingPart, PreviewRing, ProjectRing, RestoreRing
from interchange.document.Models.DocumentModel import CadDocument

model = open_document("Annulus01.SLDPRT", include_brep=False)
baseline = ProjectRing(model)
ids = {p.name: p.id for p in baseline.parameters}
edited = EditRingPart(
    baseline,
    {ids["InnerRadius"]: 13.0, ids["OuterRadius"]: 16.25, ids["D1"]: 10.125},
)
loaded = CadDocument.from_json(edited.to_json())
preview = PreviewRing(loaded)
volume = preview.bodies[0].topology.volume
original = RestoreRing(loaded)
```

Pass absolute millimetres keyed by the parameter IDs in the read. The names above belong to these examples. An edit may omit any unchanged lengths. Both radii are evaluated together so the new bore can exceed the old outside radius. The final bore must be positive and strictly smaller than the new outside radius. The native construction limits on lengths and resolution still apply.

The [constraint references](../../../Gotchas/Conversion/Solidworks/Readers/StockBodies/ReverseRingOwners.md) bind each radius to its circle. The extrusion parameter also updates the feature definition. All three share the original fixed centre and Front Plane sketch.

## Returning to the original design

The projection drops retained bytes and solved geometry. It keeps the original parameter values, source digest, save time and internal file locator. Each edit proves the original file by generating it again, matching its digest, reading the result and checking the whole design. Repeated edits retain this same baseline. A relocated input label can differ from the internal file locator. The encoder must reproduce the original physical file. Use the same compressor for projection and restoration.

`PreviewRing` produces a detached analytic solid with a bore, two annular faces and an outer cylinder. Keep the editable document for subsequent edits. A preview has no restoration metadata. This API never publishes a part. Saved vendor files, arbitrary region selection, native edit, save and reopen qualification remain outside this change.

## Evidence

Windows SDK 80ebdd660f4ee1f5090776b20078193c7476e2d8 used both reads of 16 generated rings from eccd9b1eb5cb6070c43cd17c15bff5d3e5286db4. All 128 bore, outer wall, depth and simultaneous edits restored the exact baseline JSON after reloading. All 64 full and design-only pairs produced identical edited and preview hashes. Maximum area and volume differences were below 5e-13 mm² and 1e-12 mm³. All centroids matched. After moving the adapter calls behind the qualified API boundary, 5f7b2befb8aff5bce07b80cba8d60ef26776ba93 reproduced all 128 edited rings and their analytic previews with unchanged hashes on both runtimes. Shared candidate execution is pending. No new SOLIDWORKS session, publication or native qualification.

[Python 3.13.0](../../../re/solidworks/measurements/2026/GeneratedRingEditsClassic01.json) and [Python 3.14.6](../../../re/solidworks/measurements/2026/GeneratedRingEditsModern01.json)
record the driver IDs, original and revised hashes, counts and measurements. The [integration cases](../../../tests/Convert/Solidworks/RingEdits) cover reordered inputs, relocation, successive edits, corrupt references, changed bodies, missing owners and inverted walls.

The [translated seam case](../../../Gotchas/Conversion/Solidworks/Geometry/RingBoundsInMillimetres.md) changes two valid radii to distinct values whose endpoints coincide in millimetres. It requires the complete edit to fail while preserving the original editable history and its restoration. Shared queue execution remains pending.
