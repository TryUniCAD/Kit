# Decode planar external vertex points from counted sketch members

Run the pinned SOLIDWORKS reader and inspect sketch point geometry in mm
and external_point_metres in metres. The reader checks the component class
declaration, wrapper tags, counted slot and planar tail. The Vertex and
V?rtice labels identify the supported names. The local point retains its
record bytes. Source topology and edit propagation remain unproven.

Across 58 retained parts, 101 formerly opaque records in 17 files became
points. Of these, 94 coincide with another vector in the same sketch within
1e-8 mm. This comparison is corroboration only. Seven dimension bindings
are now [held](../../../../../Gotchas/Research/Offline/VertexDimensionConflicts.md).
Eight CLI checks, fifteen origin cases and nine archive mutations passed.
See [revision evidence](../../../../../../re/automation/Acceptance/RadialSource/VertexPoints.json).
Native qualification remains open.
