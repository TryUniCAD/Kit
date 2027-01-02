# Edit generated SOLIDWORKS circle and ellipse profiles

Use `EditBossProfile` on a [portable measured model](SolidworksGeneratedPartSdk.md) to move and resize a circle or change the location, semiaxes and orientation of a full ellipse. The input and result must have the same curve type. The supported design has a single forward blind boss on the Front Plane. Coordinates and lengths are in millimetres. The ellipse major direction is a signed unit vector.

## SDK

The example switches the circle from a radius to a diameter and changes the boss depth separately. It also shows how to move and rotate a full ellipse.

```python
from convert import open_document
from convert.api.EditBossProfile import EditBossProfile
from convert.api.EditPartSizes import EditPartSizes
from interchange.geometry.Models.GeometryConics import EllipseGeometry
from interchange.geometry.Models.GeometryCurves import CircleGeometry
from interchange.geometry.Models.VectorPlane import PlaneVector

round_part = open_document("CircleRadius/Editable.json")
circle = CircleGeometry(PlaneVector(7.125, -5.675), 11.475)
moved = EditBossProfile(round_part, circle, Diameter=True)
depth_id = moved.feature_timeline[0].parameter_ids[0]
beta = EditPartSizes(moved, {depth_id: 17.825})

oval_part = open_document("EllipseFrontA/Editable.json")
ellipse = EllipseGeometry(
    PlaneVector(-12.375, 9.125),
    PlaneVector(0.7518398074789775, -0.6593458151000688),
    17.625,
    11.25,
)
rotated = EditBossProfile(oval_part, ellipse)
height_id = rotated.feature_timeline[0].parameter_ids[0]
oval_b = EditPartSizes(rotated, {height_id: 21.625})
```

A circle always stores its geometric radius. The example's driving diameter is 22.95 mm. Use `Diameter=False` for a radius driver or omit the option to keep the current convention. The centre remains fixed by its original sketch relation. Ellipse edits take the [authored direction vector](../../../Gotchas/Conversion/Solidworks/Archive/EllipseAxisRounding.md) and do not accept a circle dimension option. Existing [circle](../../../../re/solidworks/records/CircleBossWriter2026.md) and [ellipse](../../../../re/solidworks/records/EllipseBossWriter2026.md) preparation limits still apply.

The operation returns a new document. Use `model.to_json()` to serialize an edit. Preserve its source metadata, including `solidworks.original_conic` when present. The original size record owns the circle's driving value. The extra record retains its original centre and dimension mode or the original full ellipse. Returning to the original profile clears this extra record. Publication rebuilds the exact original first, then checks the target projection and the exact native measurement. Even a change in centre alone requires its own measurement. Use the actual target locator, target epoch and compression mode.

## Evidence

On 2027-01-01 [revision c100d3b10586](https://github.com/TryUniCAD/Kit/commit/c100d3b105864d4810c8360c3960ba6ab770a9a3) used the public SDK on Windows 11 with Python 3.13.0, zlib 1.3.1 and classic compression. Each direction started with the other editable Kit model and the corresponding design edits. There were no SLDPRT inputs. Each resulting archive and its fresh Kit JSON matched the [independently generated target](https://github.com/TryUniCAD/Kit/commit/2c0c2f49689e72f33b2f8fb947a290e37a013a92) byte for byte.

| Output | Bytes | SHA-256 |
| --- | ---: | --- |
| Circle diameter | 8,421 | `62a07340be437efe6464cf7e0599ffa5e1f9d208b6c8976311bfb0fe15d54b64` |
| Circle radius | 8,403 | `fac76de7a6724c18f09bd1f8a15f1a870750d716b7968cac28da2eb1565b69eb` |
| Ellipse Front B | 8,119 | `fe458bf78236bd9c3504b56e316e4b3d76e51fd095f793116c59bea9405ff996` |
| Ellipse Front A | 8,120 | `d50a60ef25042579d835586d5f3a777e84c76fd395100e8a8964bb304619e581` |

The [shared suite](../../../../tests/Convert/Solidworks/PlainWriting/ColdDocuments/ConicProfile) covers both pairs, source restoration, invalid geometry, stale dimensions, unmeasured changes and intact output on refusal. Candidate execution is pending. No new SOLIDWORKS session ran. Strict solid geometry, other profiles and general native acceptance remain separate.
