# Reading generated circular bosses on offset planes

`open_document` reconstructs a generated circular boss on an offset from Front, Top or Right. The supported part has one active configuration, a centred circle fixed to its local origin, one driving radius and a forward blind extrusion. The offset may be on either side of the principal plane.

```python
from convert import open_document
from interchange.Features.FeatureKinds import RefPlaneFeature

part = open_document("Generated.SLDPRT")
datum, = (step for step in part.feature_timeline if isinstance(step.definition, RefPlaneFeature))
signed_mm = datum.definition.offset.value
distance, = (driver for driver in part.parameters if driver.id == datum.parameter_ids[0])
body, = part.bodies
centre_mm = body.attributes["solidworks.body_centroid_mm"]
volume_mm3 = body.topology.volume
area_mm2 = body.topology.surface_area
```

The plane's D1 is positive. Its signed definition moves the sketch along the principal normal. The extrusion direction stays fixed. Follow the sketch's `support_plane_id` to the translated plane and the definition's `reference_plane_id` to the principal support. Use `include_brep=False` for the same design without a derived solid. Existing saved-body and raw partition routes retain priority.

## Proof and limits

The [typed reader](../../../../../../src/convert/adapters/solidworks/Core/TypedResolved/OffsetPlanes/ReadOffOwners.py) follows native references to three distinct drivers. The [design proof](../../../../../../src/convert/adapters/solidworks/Core/TypedResolved/OffsetPlanes/ProveOffset.py) reconstructs all ten streams in order from a new projection, including the header identity and epoch. Strict reads reject discrepancies in either geometry mode. A partial read can preserve the input without deriving a solid.

The [solid builder](../../../../../../src/convert/adapters/solidworks/Core/TypedResolved/OffsetPlanes/ReadOffset.py) uses the verified sketch frame and the positive depth. It produces a cylindrical wall and two planar caps. The centroid lies half the depth beyond the signed origin. Keep [both distance conversions](../../../../../Gotchas/Conversion/Solidworks/Geometry/OffsetDriverAndOriginRoundDifferently.md) consistent.

The [preparation inputs](../../../Construction/SharedOffsetPlanes.md) remain internal. This scope adds no public offset writing, editing API, certification of vendor saves or native qualification. The rich reader retains a separate unresolved name diagnostic for the Lights and Cameras system entry. The original-source campaign and its reserved cases remain separate.

## Evidence

At [`586ebf7e29e8`](https://github.com/TryUniCAD/Kit/commit/586ebf7e29e848e0d35d04104d0b534165a9e59e), the Windows SDK read all [18 generated archives](../../../../../../re/solidworks/measurements/2026/SharedOffsetPlanes01.json) in strict solid and design-only modes from paths and memory. Each of the nine authored designs used both compression policies. The full in-memory document survived JSON round trip. The independent editable projection rebuilt each archive byte for byte and reproduced its solid without the source bytes.

The [Windows receipt](../../../../../../re/solidworks/measurements/2026/GeneratedOffsetSolids01.json) compares the derived bodies to the authored cylinder dimensions. Maximum relative error was 4.86 × 10⁻¹⁶ for volume and 2.95 × 10⁻¹⁶ for area. The largest centroid coordinate error was 3.56 × 10⁻¹⁵ mm. These comparisons use analytic geometry. No new SOLIDWORKS session ran.

The [shared integration cases](../../../../../../tests/Convert/Solidworks/OffsetSolids) include altered stream order, a conflicting header epoch, a profile selecting the wrong support and a stale plane driver. Candidate execution is pending.

## Round-trip guard

Check the exact unrounded display during length recovery. Require distinct feature names and a complete set of generated streams during offset readback, including design-only reads. [Details](../../../../../Gotchas/Conversion/Solidworks/Archive/Configuration/UnroundedMillimetreCandidate.md). Shared execution of the new cases is pending.
