# A measured through-all cut has no numeric depth

The two-stock example can regenerate its measured native archive. A public Kit JSON export should preserve the first stock as the cut target and leave the other body untouched.

On Windows 11 the SDK at [dc95e39219cf](https://github.com/TryUniCAD/Kit/commit/dc95e39219cf2719df06c3ba1beaba883286cbae) regenerated the source but stopped at feature `sldprt:feature:25` with `depthless extrusion reconstruction is unqualified`. Internal JSON serialization had missed the separate registry and adapter history checks. The cut ends through all material in its selected body. Assigning a finite length would change its meaning.

Use the measured native-to-JSON route. After exact source regeneration the two checks recognize only the specific projected document and selected JSON writer during that operation. Ordinary depthless models, copies and subsequent direct JSON writes still lack that proof. See the [integration driver](../../../../re/tooling/sw2026/CheckPartSdk.py) and [generic refusal coverage](../../../../tests/Convert/Solidworks/Core/NativeWrites/EndWriteTests.py).
