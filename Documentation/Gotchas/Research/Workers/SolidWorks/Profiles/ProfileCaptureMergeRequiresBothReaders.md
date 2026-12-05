# Preserve both profile readers during capture integration

The main branch added `ProfileContours(Sketch)` while the campaign added region
and selected-profile topology measurement to the same `ProgramMeasure.cs` method.
Replacing the file with either branch's version would discard the other reading.

Use a three-way merge from the common ancestor. Retain the `contours` reading,
`profile_topology` reading and `selected_profile_topology` extrusion reading.
The existing recursive source inventories must include both reader files before
compiling or freezing a new capture. Retain old source receipts unchanged.

[Source inventory](../../../../../../re/CadCaptureDelivery20261204/CompileSourcePins.json)
records the combined compile set. Compilation or preparation does not establish
native geometry or lifecycle acceptance.
