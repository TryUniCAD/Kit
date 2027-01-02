# Reading generated principal revolutions as solids

`open_document` now recovers one generated rectangular revolution around its selected construction line on the Right or Top plane. The result retains a driving angle in radians, four unary sketch constraints and the signed world axis. The first boss creates a new body. The sketch step and the consumed sketch reference the same native datum.

```python
from convert import open_document
from interchange.Features.FeatureAngleRev import AngularRevolve

part = open_document("Generated.SLDPRT")
step, = (item for item in part.feature_timeline if isinstance(item.definition, AngularRevolve))
axis = step.definition.AxisDirection
volume = part.bodies[0].topology.volume
centre = part.bodies[0].attributes["solidworks.body_centroid_mm"]
```

With `include_brep=False`, the design remains available without the boundary or mass properties. For the full read Kit constructs the two cylindrical surfaces and four planar faces, including both angular caps. Measures use millimetres, square millimetres and cubic millimetres. The centroid uses the annular sector's angular bisector and its volume-weighted radius.

[Typed owners](../../../../../../src/convert/adapters/solidworks/Core/TypedResolved/Revolves/ReadRevolve.py) resolve the end, parameter, line handle and [actual datum](../../../../../Gotchas/Conversion/Solidworks/Archive/Metadata/RevolveSketchSupport.md). [Regeneration](../../../../../../src/convert/adapters/solidworks/Core/TypedResolved/Revolves/ProveRevolve.py) uses the linked design, the part's own destination and the recorded event. Only a single original Kit creation event in Header2 selects this path. Unstamped histories stay on the ordinary reader. All ten logical streams and their order must agree. Strict reads refuse failed regeneration even with `include_brep=False`, since the provisional support can be wrong. A partial read retains the original projection without a synthetic solid. Existing cache handling and raw extraction remain separate.

The scope excludes original vendor saves, thin walls, cuts, full turns, additional features, other end modes and native publication. The existing diagnostic for the missing Lights and Cameras name record remains visible. This change does not qualify the entire document.

## Evidence

[The Windows SDK run](../../../../../../re/solidworks/measurements/2026/SharedRevolveSolids01.json) used [revision `ddab1289569c`](https://github.com/TryUniCAD/Kit/commit/ddab1289569c4284dde1e4bc470c01f2a0326f94) with Python 3.13.0 and zlib 1.3.1. It generated two authored designs with both encoders and opened each file with and without geometry. The input requests were already disclosed by [#244](https://github.com/TryUniCAD/Kit/pull/244). The [shared preparation](../../../Construction/SharedPrincipalRevolves.md) defines the writer boundary.

| Plane and sweep | Axis direction | Volume (mm³) | Area (mm²) | Faces / edges / vertices |
| --- | --- | ---: | ---: | --- |
| Right, 75° forward | +Y | 11620.515082581 | 3107.832994739 | 6 / 12 / 8 |
| Top, 169° reverse | +Z | 44804.312142666 | 8900.666117151 | 6 / 12 / 8 |

Both classic files matched the previously measured digests. Both quick files have different digests. Across the four solids, the maximum relative volume difference against the [historical open phase](../../../../../../re/solidworks/measurements/2026/SdkPrincipalRevolveMacNative01.json) was below 7 × 10⁻¹⁶ and the largest centroid coordinate difference was below 8 × 10⁻¹⁵ mm. These comparisons give no new native acceptance or held-out coverage. The 60 reserved saves were left closed.

[Integration cases](../../../../../../tests/Convert/Solidworks/RevolveSolids) cover both encoder families, design and solid agreement, JSON reconstruction and refusals for a changed biography or an extra partition. Shared candidate execution is pending.

## Round-trip guard

Verify stamped revolution designs even when an extra cache name is present. The strict read checks now exercise both the biography and the ghost partition in both modes. [Details](../../../../../Gotchas/Conversion/Solidworks/Archive/Metadata/RevolveCacheName.md). Shared execution of the new cases is pending.

## Design-only adapter reads

When using `SldprtAdapter.read`, setting `include_brep=False` takes precedence over [a simultaneous raw extraction request](../../../../../Gotchas/Conversion/Solidworks/Archive/Metadata/DesignOnlyRawExtraction.md). The design must pass the same ordered stream and datum proof. This combination has [shared integration cases](../../../../../../tests/Convert/Solidworks/RevolveSolids/RevStreamTests.py) pending remote execution. The earlier Windows measurements do not cover the new option combination.
