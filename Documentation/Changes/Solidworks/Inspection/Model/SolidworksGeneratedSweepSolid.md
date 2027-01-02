# Read a generated quarter-arc sweep as a solid

The strict SDK reader now returns a solid for a supported generated bar swept through a quarter turn. The circle and arc sketches, diameter, radius, density and final sweep stay editable.

```python
from convert import open_document

part = open_document("SweepArcNear.SLDPRT")
body, = part.bodies
print(body.topology.volume, body.topology.surface_area)
print(body.attributes["solidworks.body_centroid_mm"])
print(body.attributes["solidworks.body_mass_kg"])
```

Volume uses cubic millimetres, area uses square millimetres and centroid coordinates use millimetres. Mass uses kilograms. Use `include_brep=False` for the design alone. Use `extract_brep` on the original file for its two native support packets. A full read retains source metadata. Use the [measured JSON route](../../../Commands/Parts/SolidworksPartConversion.md) for a separate, editable input without the archive.

## What qualifies

The [supported sweep](../../Construction/SolidworksSharedSweep.md) uses a Right Plane circle centred at the origin and a Front Plane quarter arc that starts there. Its two sketch dimensions and body density belong to their actual owners. A single initial generation stamp identifies a candidate for reconstruction. The [reader](../../../../../src/convert/adapters/solidworks/Core/TypedResolved/Geometry/SweepSolid.py) must also generate every decoded stream from the projected part and compare all names and bytes in order.

The embedded section sheet and ghost wire geometry are construction inputs. The reader decodes their framing first and keeps them separate from the result. The ghost must be the only cache station. Nested blocks must [use one consistent compression mode](../../../../Gotchas/Solidworks/Archive/Sweeps/NestedSweepCompressionChangesTwoStreams.md). The reader restores the caller's compression settings after each attempt. A supported readback can use the host, classic or quick encoder. Publishing still requires the exact measured archive.

The [quarter tube](../../../../../src/convert/Geometry/SweptTube/BuildQuarter.py) has a torus wall and two planar ends. Both circular edges have a seam anchor, two oppositely directed uses and parameter curves on each adjacent face. The neutral body counts the two seam anchors as vertices. The [physical measures](../../../../../src/convert/Geometry/SweptTube/QuarterMetric.py) include the finite section's contribution to the centroid. These geometry routines come from [the earlier sweep work](https://github.com/TryUniCAD/Kit/tree/3c55f9f0b30e67b4645774953c1684c1a198de16/src/convert/Geometry/SweptTube). No previous archive writer or alternate field definitions were imported.

Native saves, other paths, twist, guide curves and thin sweeps are outside this change. A successful strict read gives no additional native acceptance.

## Evidence

On Windows 11, [SDK revision 4e21496e3cd0](https://github.com/TryUniCAD/Kit/commit/4e21496e3cd04649f68444e72a6516c6f3317965) built both measured files from editable JSON and measurements, reopened them with default geometry and wrote the complete documents again. Both original and rewritten archives matched the [measured digests](../../../../../re/solidworks/measurements/2026/SdkStandardSweepReceipt01.json).

| Part | Volume (mm³) | Area (mm²) | Mass (kg) | Largest centroid difference (mm) |
| --- | ---: | ---: | ---: | ---: |
| SweepArcNear | 2644.633978 | 1341.397840 | 0.002728469 | 3.56 × 10⁻¹⁵ |
| SweepArcWide | 6651.455679 | 2533.606328 | 0.006862307 | 8.89 × 10⁻¹⁵ |

The relative differences of volume, area and mass from the earlier initial native states were below 3 × 10⁻¹⁶. No new SOLIDWORKS session ran. The [integration cases](../../../../../tests/Convert/Solidworks/PartConversion/SweepSolid) include both encoders, two other designs, raw extraction, foreign support packets and stale geometry. Shared candidate execution remains pending.
