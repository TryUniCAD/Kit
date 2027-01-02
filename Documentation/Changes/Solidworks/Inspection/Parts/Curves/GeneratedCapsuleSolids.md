# Generated capsule solids

B08-CapsuleRead adds a strict read path for the [shared capsule constructor](../../../Construction/SharedCapsuleBosses.md). Each part has one blind boss on the Front or Top Plane. The sketch has two lines and two positive semicircles. One driving depth belongs to the boss.

## Use

Call `open_document(path)` from `convert` on a generated SLDPRT. For bytes, pass `source_format="solidworks.sldprt"`. Set `include_brep=False` for the same feature history, driver, sketch and support without a solid. Output lengths are millimetres. The D1 parameter retains the original value in metres in its `native_value` attribute. The sketch retains six metre coordinate pairs in `solidworks.capsule_points_m` for precision. The returned document also retains the original source for provenance.

The default read derives a closed solid. The two planar ends follow the exact ordered loop. Two side planes and two half cylinders connect them. The body topology includes surface area, volume and axis-aligned bounds. Its `solidworks.body_centroid_mm` attribute gives the centroid in model space. Raw Parasolid extraction remains unavailable.

## Verification path

The [reader](../../../../../../src/convert/adapters/solidworks/Core/TypedResolved/Capsules/BindCapsule.py) recognizes a possible generated capsule through the typed sketch tables or its four edge markers. It requires an ordinary generated part without a saved kernel body. [Owner recovery](../../../../../../src/convert/adapters/solidworks/Core/TypedResolved/Capsules/Owners/ReadCapOwners.py) follows both plane references, point handles, arc centres, profile parent and depth parameter. It checks the graph, winding and tangency before accepting the sketch.

The [stream comparison](../../../../../../src/convert/adapters/solidworks/Core/TypedResolved/Capsules/ProveCapsule.py) constructs a fresh archive from the typed design, document units, locator and creation time. Names, order and logical contents of all streams must agree. Both read modes use this proof. A failed proof on the recognized path raises in strict mode. A partial read can retain unqualified source data without a derived capsule body.

The [closed loop](../../../../../../src/convert/adapters/solidworks/Core/TypedResolved/Capsules/CapProfile.py) alternates array entries in boundary order. The right radius comes from the right centre and its first join. The axis between centres determines the start direction. The two angular intervals each span a positive half turn. The [solid builder](../../../../../../src/convert/adapters/solidworks/Core/TypedResolved/Geometry/Capsules/CapsuleBody.py) uses the four actual joins for both caps and their connecting edges.

## Evidence

At `2b6d14c7b8f509e2a4112332b1d8f62bdf431970` the Windows SDK read the [32 generated archives](../../../../../../re/solidworks/measurements/2026/GeneratedCapsuleSolids01.json) from [the earlier preparation set](../../../../../../re/solidworks/measurements/2026/SharedCapsuleBosses01.json). There are 16 distinct source documents and two compression choices. File reads with geometry and byte reads in design mode agreed on the feature timeline, sketch, parameters and supports. All 32 full projections and their detached editable and solid views survived JSON serialization and reconstruction. Each solid had one closed shell, six faces, twelve edges and eight vertices.

The independent calculation used the authored radius `r`, distance between centres `l` and depth `d`. The section area is `πr² + 2rl`, its perimeter is `2πr + 2l`, and the centroid is halfway between the two centres at half depth. Bounds use the projection of half the centre segment on each local axis plus the radius.

| Measure | Maximum observed difference |
| --- | ---: |
| Depth | 0 mm |
| Volume, relative | 8.30 × 10⁻¹⁴ |
| Surface area, relative | 1.20 × 10⁻¹⁴ |
| Centroid component | 8.89 × 10⁻¹⁶ mm |
| Bound component | 1.14 × 10⁻¹³ mm |

The [shared cases](../../../../../../tests/Convert/Solidworks/CapsuleReading) cover the original and changed depths, both input units and compressors, inconsistent headers, identities, stream order and arc incidences. The [depth unit](../../../../../Gotchas/Conversion/Solidworks/Readers/Sketch/CapsuleDepthUnits.md) and [list representation](../../../../../Gotchas/Conversion/Solidworks/Readers/Sketch/CapsuleModelLists.md) notes describe two pitfalls.

## Limits

The diagnostic about the missing native name record for Lights and Cameras remains. This work covers generated parts only. It adds no general mixed contour, native slot tool, geometric constraints, radius or length dimensions, public export or measured SOLIDWORKS acceptance. Native controls, edits, rebuilds and fresh reopen remain outstanding. No reserved input was opened. Rank 14 remains incomplete.

## Round-trip guard

Use the same arc reconstruction as preparation and verify design-only reads against the complete archive. Exercise three short translated centre lines in both read modes. [Details](../../../../../Gotchas/Conversion/Solidworks/Readers/Sketch/CapsuleDesignCache.md). Shared execution of the new cases is pending.
