# Read both solids of a generated through cut

The default SDK reader now derives two separate solids for the [supported cut](../../Construction/SolidworksSharedThroughCut.md). The first block owns a circular through hole or a notch at one side. The other block keeps its original size and position.

```python
from convert import open_document

part = open_document("GeneratedTwoStockGraph01.SLDPRT")
for body in part.bodies:
    print(body.id, body.final_feature_id, body.topology.volume)
    print(body.topology.surface_area, body.attributes["solidworks.body_centroid_mm"])
```

The design retains the selected first body, through-all end condition and both depth drivers. Each body has its own closed shell and world bounds. Volumes use cubic millimetres, areas square millimetres and centroid coordinates millimetres. Use `include_brep=False` for the design alone. Use the [measured JSON route](../../../Commands/Parts/SolidworksPartConversion.md) for an editable input without the retained archive metadata of a full read.

## What qualifies

The shared constructor must reproduce the names, order and contents of every decoded stream from the projected part. The [reader](../../../../../src/convert/adapters/solidworks/Core/TypedResolved/Geometry/Stocks/StockSolids.py) matches the body identities before combining the shells. The Front Plane stock becomes the cut result. The Right Plane stock maps positive sketch width to negative world Z and forward depth to positive world X.

A fully enclosed tool adds two inner loops to the planar ends and one inward cylindrical face. An open notch replaces the intercepted straight section with an arc. The [signed distance](../../../../Gotchas/Solidworks/Archive/ThroughCut/NotchCentresCanFallInsideTheStock.md) from the centre to the side determines the removed area and its first moment. The geometry adapts the pocket and notch work from [#249](https://github.com/TryUniCAD/Kit/pull/249) without importing its separate archive writer or field definitions.

This projection supplies no raw Parasolid payload. A blind cut, crossing two sides, touching a corner, selecting the second stock or using an arbitrary SOLIDWORKS save remains outside this scope. Publication requires an exact measurement even after a successful strict read.

## Evidence

On Windows 11, [SDK revision 036f4ae2438e](https://github.com/TryUniCAD/Kit/commit/036f4ae2438e74bc21fd81e6826fe84d6bee2400) built the measured part from editable JSON and the measurement envelope, reopened it with default geometry and wrote the complete document. Both 8,574-byte archives matched the SHA-256 digest in the [native receipt](../../../../../re/solidworks/measurements/2026/TwoStockColdNative01.json).

| Body | Initial producer | Final feature | Faces | Volume (mm³) | Area (mm²) | Centroid (mm) |
| --- | --- | --- | ---: | ---: | ---: | --- |
| 101 | SteadyStock | ThroughFeature | 8 | 1256.306036 | 868.169392 | 21, −8.886027, 6 |
| 102 | MovingStock | MovingStock | 6 | 1120 | 664 | 5, 8, 9 |

Both volumes matched the earlier native initial state. The largest relative area difference was below 3 × 10⁻¹⁶ and the largest centroid difference below 4 × 10⁻¹⁵ mm. No fresh SOLIDWORKS session ran. The [integration cases](../../../../../tests/Convert/Solidworks/PartConversion/CutSolids) cover an enclosed hole, notches on either side of a semicircle, both encoders, body ownership, geometry, JSON, changed selections and rejected writes. Only one classic archive has native evidence. Shared candidate execution remains pending.
