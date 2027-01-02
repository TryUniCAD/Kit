# Read generated circle and ellipse bosses as solids

The default strict part reader now constructs a solid for a supported generated conic boss with no saved kernel body. It retains the editable sketch, the driven extrusion, the original source and the actual support plane.

```python
from convert import open_document

part = open_document("EllipseFrontA.SLDPRT")
body, = part.bodies
print(body.topology.volume, body.topology.surface_area)
print(body.attributes["solidworks.body_centroid_mm"])
print(len(part.brep.faces), len(part.brep.edges))
```

Volume is in cubic millimetres, area in square millimetres and centroid coordinates in millimetres. Use `include_brep=False` for the design alone. The complete read retains native source data and file paths. Use the [measured JSON conversion](../../../Commands/Parts/SolidworksPartConversion.md) for a separately editable model without those source bytes.

## What qualifies

The reader checks the version 19000 header, obtains the original name and save time from its typed self reference, and regenerates the ordered stream names and contents from the projected design. The [comparison](../../../../../src/convert/adapters/solidworks/Core/TypedResolved/Geometry/Conics/ProveConic.py) must match every decompressed stream. The reader never opens the referenced path. Installed compression libraries can differ. The writer still checks the exact archive, readback and measurement before publication.

- A fixed circle with one radius or diameter driver can form a forward Front Plane boss or reversed Top Plane boss. The cylinder uses the sketch frame and the signed interval along its normal.
- A forward Front Plane full ellipse uses two rational quadratic rims, a translated rational wall and the two uses of the vertical seam. The projected principal axes determine the bounds. Volume follows the section area and depth. The wall area uses the elliptic integral for the perimeter.

The implementation reuses [circular extrusion](../../../../../src/convert/Geometry/Extrude/Circular/CircularExtrude.py) as in [the circle work](https://github.com/TryUniCAD/Kit/blob/c0f28702d0ee167fd67fc144bf4e9f8fa42c2210/src/convert/adapters/solidworks/Core/TypedResolved/Geometry/Circles/ColdCircle.py) and the [ellipse geometry](https://github.com/TryUniCAD/Kit/tree/4936ee214004d2d789caf1dce36ac9db3e23bdaf/src/convert/adapters/solidworks/Core/TypedResolved/Ellipses/Geometry). It uses the current shared archive constructors and their existing profile limits.

Kernel payloads and cache stations keep their existing priority. Extracting raw kernel bytes from these generated parts still fails. A conflicting stream prevents derivation. A partial read can still return the design without a solid. This does not cover arbitrary vendor saves, partial ellipses, cut profiles or other boss histories.

## Evidence

On Windows 11, [SDK revision 7ebf5db8c6b9](https://github.com/TryUniCAD/Kit/commit/7ebf5db8c6b97e0fd4468d622a5a3a4e38e3917b) generated each archive from editable JSON and the existing measurement, opened it with default geometry and wrote the complete document to a binary stream again. The initial and final archives matched the independently recorded [circle](../../../../../re/solidworks/measurements/2026/SdkCircleNative01.json) and [ellipse](../../../../../re/solidworks/measurements/2026/SdkColdEllipseReceipt01.json) digests. The comparison uses the original native observations before editing.

| Case | Faces | Edges | Volume (mm³) | Relative volume difference | Largest centroid coordinate difference (mm) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Circle diameter | 3 | 2 | 7373.688715 | 2.22e-16 | 8.88e-16 |
| Circle radius | 3 | 2 | 2983.467411 | 1.11e-16 | 8.88e-16 |
| Ellipse Front A | 3 | 3 | 7822.105513 | 2.08e-7 | 7.59e-7 |
| Ellipse Front B | 3 | 3 | 13470.621609 | 2.11e-9 | 9.85e-7 |

The largest relative surface area difference was 2.92e-7. The [shared SDK integration cases](../../../../../tests/Convert/Solidworks/PartConversion/ConicSolids) also cover reversed circles, an additional ellipse, stale solids, raw extraction, unrepresented streams and JSON replay. Candidate execution is pending. No new SOLIDWORKS session ran. The four measured archives remain the only qualified outputs here.

The additional [small offset circle](../../../../Gotchas/Solidworks/Archive/Sketches/ExactDisplayCandidate.md) requires the exact unrounded quotient during coordinate recovery. Decimal candidates retain precedence and each candidate must reproduce the original word. The joined stock reader still runs first. The additional circle awaits shared queue execution and has no new native measurement.
