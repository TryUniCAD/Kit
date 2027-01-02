# Read generated sized and chamfered blocks as solids

Open a part with the default SDK reader to get its editable feature history and boundary representation together.

```python
from convert import open_document

part = open_document("UnequalDistanceEdge.SLDPRT")
body, = part.bodies
print(body.final_feature_id, body.topology.face_count)
print(body.topology.volume, body.topology.surface_area)
print(body.attributes["solidworks.body_centroid_mm"])
```

The volume uses cubic millimetres, the area square millimetres and the centroid millimetres. A complete read retains the source and its original path. Use `include_brep=False` for design-only inspection or [measured JSON conversion](../../../Commands/Parts/SolidworksPartConversion.md) for a separate, editable input without a retained native file.

## How the reader qualifies a block

The [reader](../../../../../src/convert/adapters/solidworks/Core/TypedResolved/Geometry/ProveBoss.py) reconstructs the projected design with its own name, locator, save time and units. It compares all decoded streams in order, including their names. The same check applies to [circle and ellipse bosses](SolidworksGeneratedConicSolids.md). No referenced path is opened.

- A [sized rectangle](../../Construction/SolidworksSharedSizedRectangle.md) starts at the Front Plane origin with a driving width and height. The forward blind boss has a driving depth or the half-width equation. The origin point belongs to the sketch and stays outside the four-edge boundary.
- A [chamfer](../../Construction/SolidworksSharedChamfer.md) has one selected straight edge and a distance face on a rectangular stock. The first setback follows the selected face normal. The second follows the other transverse axis. Equal mode uses the first distance for both. The reader clips the selected corner and extrudes the resulting pentagon along the edge, beginning at its lower station. The final body remains owned by the chamfer.

The [block construction](../../../../../src/convert/adapters/solidworks/Core/TypedResolved/Geometry/BuildBlock.py) adapts the [earlier corner clipping method](https://github.com/TryUniCAD/Kit/blob/559f3b74d68ab988ef0d2cc32fa8e7898d68afd3/src/convert/adapters/solidworks/Core/TypedResolved/Chamfers/BuildChmfGeom.py) to the shared plan in metres. The reader converts distances and bounds to millimetres, then compares volume from the cross section with signed tetrahedral moments from the closed faces. It also checks body ownership and topology.

Native kernel data and cache stations keep their existing priority. These generated solids supply no raw kernel payload. A stream mismatch prevents derivation. A non-strict read can return a design without the solid. Complete readbacks must still match on rewrite and publication requires the exact archived measurement. Multi-edge and angled chamfers, arbitrary vendor saves and other feature histories remain outside this change.

## Evidence

On Windows 11, [SDK revision bfadb98415ab](https://github.com/TryUniCAD/Kit/commit/bfadb98415abe4376391a333832291626acee1fb) built four files from editable JSON and measurements, opened them with strict geometry and wrote the complete documents again. All original and final digests match the [width and depth](../../../../../re/solidworks/measurements/2026/SdkWidthDepthPreparationNative01.json) and [edge chamfer](../../../../../re/solidworks/measurements/2026/ChamferDistancePairGenerated01.json) observations.

| Design | Faces | Edges | Volume (mm³) | Area (mm²) |
| --- | ---: | ---: | ---: | ---: |
| Driving depth | 6 | 12 | 13298.526367 | 3570.156250 |
| Half-width depth | 6 | 12 | 13298.526367 | 3570.156250 |
| Equal setback | 7 | 15 | 55443.603516 | 10013.564833 |
| Two setbacks | 7 | 15 | 55283.642578 | 9983.306695 |

The two sized designs have the same dimensions before editing and distinct equation ownership. Independent calculations from the editable dimensions subtracted the triangular prism at the selected corner for each bevel. Volume and area agreed at the reported precision. The largest centroid coordinate difference was below 4 × 10⁻¹⁵ mm. The compact receipts omit the initial native mass values, so these geometric comparisons use the design dimensions. No new SOLIDWORKS session ran.

The [integration cases](../../../../../tests/Convert/Solidworks/PartConversion/BlockSolids) also cover different dimensions, selections and names. Candidate execution and broader native qualification remain pending.
