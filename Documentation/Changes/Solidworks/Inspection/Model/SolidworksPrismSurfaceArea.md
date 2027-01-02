# Preserve the surface area of a generated SOLIDWORKS prism

The strict reader returns the surface area of a straight-sided blind boss when it builds the solid from an uncached typed line loop or a [qualified terminal rectangle](../Parts/SolidworksConstrainedBossGeometry.md).

```python
from convert import open_document

part = open_document("reconstruction.SLDPRT")
body, = part.bodies
print(body.topology.surface_area, body.topology.volume)
print(body.attributes["solidworks.body_centroid_mm"])
```

Area uses square millimetres, volume cubic millimetres and centroid coordinates millimetres. Forward and reversed depths use the same positive height. Area is twice the planar section area plus its perimeter times the height. The [builder](../../../../../src/convert/Geometry/Extrude/Polygon/PolygonExtrude.py) already computed it. Previously the [projection](../../../../Gotchas/Solidworks/Archive/Sketches/PrismAreaCanBeLostAtProjection.md) kept only the boundary.

The [reader](../../../../../src/convert/adapters/solidworks/Core/TypedResolved/Geometry/PrismResult.py) now carries the section measures with the derived solid. Only the same selected body can receive them. The closed shell must be a single solid. Its vertex bounds and the volume from its planar faces must agree with the extrusion. A cached partition retains priority. Design-only reads have no surface measurement. The independent validity field, material density and measurement requirements for publication are unchanged.

## Evidence

[Windows SDK da6a4edb5b68](https://github.com/TryUniCAD/Kit/commit/da6a4edb5b680829a3bc48d5e61ff0c6a1a00d24) built 19 measured files from editable JSON and measurement envelopes with CPython 3.13 and stock zlib. Each archive opened with full geometry and underwent a second write from the typed document. All 19 initial and final digests match their measured outputs. All 20 bodies expose area, volume and centroid. The 19 files represent 17 part states because two parts use both compression modes.

The eight files below lacked area at [036f4ae2438e](https://github.com/TryUniCAD/Kit/commit/036f4ae2438e74bc21fd81e6826fe84d6bee2400). Each area now matches a separate calculation from the editable edges and depth. The earlier native initial states differ by less than 5 × 10⁻¹⁶ relative for area and volume, and less than 3 × 10⁻¹⁵ mm for each centroid coordinate.

| Part | Sides | Depth (mm) | Area (mm²) | Reports |
| --- | ---: | ---: | ---: | --- |
| Baseline reconstruction | 4 | 14.31 | 2407.678911 | [quick][base] |
| Baseline edit | 4 | 19.87 | 2931.305378 | [quick][edit] |
| Held-out reconstruction | 7 | 9.73 | 2592.731444 | [quick][held] |
| Held-out edit | 7 | 12.19 | 2867.991398 | [quick][changed] |
| Skew | 3 | 12.75 | 2631.956291 | [classic][classic] and [quick][quick] |
| Step | 6 | 18.625 | 4937.270000 | [classic][classic] and [quick][quick] |

No fresh SOLIDWORKS session ran. These are offline reproductions of existing measurements. The [integration cases](../../../../../tests/Convert/Solidworks/PartConversion/PrismSurface) compare the directed face loops with the receipts, pass the document through JSON and refuse stale area on publication. [Reversed profiles](../../../../../tests/Convert/Solidworks/PlainWriting/ReversePrep/ReversePrepTests.py) and [cache selection](../../../../../tests/Convert/Solidworks/Core/ConstrainedBossBrep) have separate coverage. Shared candidate execution is pending.

[base]: ../../../../../re/solidworks/measurements/2026/EncoderRoundTrip/BaselineReconstruction.json
[edit]: ../../../../../re/solidworks/measurements/2026/EncoderRoundTrip/BaselineEdited.json
[held]: ../../../../../re/solidworks/measurements/2026/EncoderRoundTrip/HeldOutReconstruction.json
[changed]: ../../../../../re/solidworks/measurements/2026/EncoderRoundTrip/HeldOutEdited.json
[classic]: ../../../../../re/solidworks/measurements/2026/SdkDefaultPartNative01.json
[quick]: ../../../../../re/solidworks/measurements/2026/SdkDefaultPartZlibNgNative01.json
