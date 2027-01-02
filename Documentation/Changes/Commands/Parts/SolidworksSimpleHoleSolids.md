# Simple holes on the upper end of a block

Use `PreviewHole` to reconstruct a neutral part from explicit millimetre dimensions. Its sketch hole starts at the end of one positive Z extrusion and cuts toward the base. The choice of end condition belongs to the design.

```python
from dataclasses import replace
from convert.api.PreviewHole import PreviewHole, SimpleHoleSpec

sizes = SimpleHoleSpec(
    Width=40.0,
    Height=20.0,
    Thickness=10.0,
    CenterX=10.0,
    CenterY=10.0,
    Diameter=6.0,
    BlindDepth=5.0,
)
design = PreviewHole(sizes, IncludeBrep=False)
blind = PreviewHole(sizes)
edited = PreviewHole(replace(sizes, Diameter=8.0))
through = PreviewHole(replace(sizes, BlindDepth=None))
volume = through.bodies[0].topology.volume
editable_json = design.to_json()
```

The stock starts at the origin. Its footprint spans positive X and Y. Both coordinates locate the circle relative to that corner. The complete circle must fit strictly inside the footprint. A blind hole keeps a flat floor at the stock thickness minus the cutting depth. Pass `None` explicitly for through-all. A blind depth equal to the stock thickness is invalid.

The two sketches retain the stock spans, centre dimensions and circle diameter. The extrusion drives thickness. The typed hole retains the support selection and its point, its affected body and its termination. Only blind holes have a depth driver. See [inactive through depths](../../../Gotchas/Conversion/Solidworks/Readers/StockBodies/ThroughHoleDepth.md) and [circular tool end faces](../../../Gotchas/Conversion/Solidworks/Readers/StockBodies/CircularToolEndFace.md).

The default projection includes an analytic solid. A blind hole has eight faces, including its floor. A through hole has seven faces and two open rims. Use `body.attributes["solidworks.body_centroid_mm"]` for the remaining material's centroid.

## Evidence

Windows SDK ad8e6072f26a36e0fcc70e7439476c9ce3f2e16d produced design-only and full JSON for 15 explicit simple-hole designs. All 30 pairs matched byte for byte across Python 3.13.0 and 3.14.6. Eleven designs matched 48 published witnesses from four #498 research cases at ed83013c87bf275976ed322ebdebd0b246dad37e within 2.73e-12 mm³ volume and 3.56e-15 mm per centroid coordinate. Four further designs have offline geometry only. After moving the adapter calls behind the qualified API boundary, 071e956fbb2c40ff1ae9ed317457ed555b69927e reproduced all 60 simple hole JSON files with unchanged hashes on both runtimes. Shared candidate execution is pending. No new SOLIDWORKS session, native file read, publication or catalogue qualification.

The [published controls](https://github.com/TryUniCAD/Kit/blob/4ce3123081e39790a0d4ac098aeb236d9d4b3d4f/re/automation/Acceptance/CatalogueSimpleHole/NativeEvidence.md) describe four original diameters, their edits and through variants. [Comparisons](../../../re/solidworks/measurements/2026/SimpleHoleSolidsComparison01.json) pair each row of the [independent audit](https://github.com/TryUniCAD/Kit/blob/4ce3123081e39790a0d4ac098aeb236d9d4b3d4f/re/automation/Acceptance/CatalogueSimpleHole/NativeAudit.json) with an authored design by dimensions and end condition. Multiple saved states refer to one design. All comparisons use millimetres. The largest diameter discrepancy was below 1.78e-15 mm. All eight through witnesses had zero stored depth.

- [Python 3.13.0 projections](../../../re/solidworks/measurements/2026/SimpleHoleSolidsClassic01.json)
- [Python 3.14.6 projections](../../../re/solidworks/measurements/2026/SimpleHoleSolidsModern01.json)
- [Integration coverage](../../../tests/Convert/Solidworks/HoleSolids)

## Limits

These are neutral documents with identities derived from the supplied dimensions. No source archive is required. This operation does not infer a face, an end condition or native identifiers from a file, emit a SOLIDWORKS stream, or establish that SOLIDWORKS can open a generated file. Countersinks, drill points, arbitrary supports, overlapping cuts and multiple bodies remain outside this operation.
