# A generated revolution can appear on the Front plane in the provisional timeline

At [`fb4395e3d3ce`](https://github.com/TryUniCAD/Kit/commit/fb4395e3d3ced60a59eec1bba1b27cb7acd019e7), both of the disclosed principal revolutions projected onto the first framed datum. The fallback associated their sketches with the Front plane by stream order. The selected axis belongs to a different world frame.

Resolve the consumed profile's local reference, validate its pose against the linked plane, and update the sketch and timeline dependency together. Recover the axis endpoints on that plane before applying reversal. Also count each perimeter line's own unary constraint. Applying the unconstrained line reader to this profile rejected the linked graph during the first strict generation run.

The [Windows comparison](../../../../../../re/solidworks/measurements/2026/SharedRevolveSolids01.json) records the provisional support and the corrected Right and Top references for both encoder families. The [integration cases](../../../../../../tests/Convert/Solidworks/RevolveSolids) check the selected line, support, direction and world centroid.
