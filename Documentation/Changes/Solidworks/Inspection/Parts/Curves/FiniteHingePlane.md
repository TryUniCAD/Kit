# Preview an angled plane on a generated intersection axis

Use `HingePlane` on a complete SDK read of [joined stock with a finite axis](GeneratedAxisReadback.md). Supply the positive acute angle from the Right Plane in radians. A design-only read and a full solid read produce the same result.

```python
from math import radians
from convert import open_document
from convert.api.HingePlane import HingePlane

model = open_document("HingeEnvelope.SLDPRT", include_brep=False)
plane = HingePlane(model, radians(45.0))
corners = plane.CornersMm
forward_line = plane.CenterMm, plane.Direction
```

The read must retain the original bytes. The SDK checks the complete document against a fresh read and resolves both principal plane references before reading the native endpoints in metres. The result retains the file digest, feature ID, both plane IDs and angle.

`FrameMm` has its origin at the principal intersection. Its first axis follows the Top then Right intersection toward negative Z. Its normal turns from positive X toward negative Y. The [centre of the displayed rectangle](../../../../../Gotchas/Conversion/Solidworks/Readers/StockBodies/PlaneCenterAndOrigin.md) generally differs from this origin.

`BordersMm` gives upper U, lower U, upper V and lower V. `CornersMm` starts at lower U and upper V, runs to upper U, then to lower V, and ends back at lower U. All positions are in millimetres. `Direction` is the unit vector derived by advancing the selected centre along the normal. It can differ from the frame normal in the final bit.

Only the generated axis of an origin-based plate and raised rectangular boss is supported. A saved feature, reversed axis, obtuse choice, edited read or archive-free neutral input is outside this contract. The query creates no feature, pattern, annotation or native file.

## Evidence

Windows SDK 0b1cb3806379fab3abb5d0da3b31bf857ade951d used both reads of 16 generated axis files from 7b99aaeb5b82c65f2f5897211e5a213321f90f86. All 80 full and design-only pairs produced identical plane JSON at five acute angles. At 45 degrees all 32 comparisons to four disclosed saves matched the signed borders and the forward line point exactly in millimetres. Additional sizes and angles have offline evidence only. Shared candidate execution is pending. No new SOLIDWORKS session, native plane insertion, publication or catalogue qualification.

[Windows Python 3.13.0](../../../../../../re/solidworks/measurements/2026/FiniteHingePlanesClassic01.json) and [3.14.6](../../../../../../re/solidworks/measurements/2026/FiniteHingePlanesModern01.json) record angles of 18, 28.625, 45, 61.875 and 72 degrees. The [four comparisons](../../../../../../re/solidworks/measurements/2026/FiniteHingePlanesComparison01.json) use the signed rectangles and line points in the [disclosed controls](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/solidworks/measurements/2026/LocalLinearPatternFiniteHinge01.json). Two saves have the same height. Both source unit variants and both SDK views on each runtime repeat each comparison.

See the [finite hinge rule](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/solidworks/records/LocalLinearPatternFiniteHinge2026.md), the [normal line calculation](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/solidworks/records/LocalLinearPatternPlaneDirectionRule2026.md) and the [shared integration suite](../../../../../../tests/Convert/Solidworks/HingePlane). No held-out input was used.
