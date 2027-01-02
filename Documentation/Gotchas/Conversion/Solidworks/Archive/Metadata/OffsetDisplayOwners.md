# Offset display ownership after serialization

The constructor links the display, handle, dimension and length parameter back to the offset plane. Expecting to recover those four `owner` fields from the reopened file drops the valid distance relationship.

The [Windows SDK observations](../../../../../../re/solidworks/measurements/2026/SharedOffsetPlanes01.json) show four present construction pointers and four absent fields after reading each file. From the plane, follow `f6f8.f98` to the display, then `f850[0].o` to the handle, `ff0` to the dimension and `f28` to the D1 parameter. Verify the concrete classes and the plane and component IDs. The [integration case](../../../../../../tests/Convert/Solidworks/SharedOffset/CheckPlaneLink.py) checks both directions at their respective stages.
