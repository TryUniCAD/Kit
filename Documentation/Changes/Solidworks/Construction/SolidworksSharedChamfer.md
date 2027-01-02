# Distance chamfer writer with shared reader fields

The SOLIDWORKS part writer can now prepare one rectangle block with one chamfer on one straight edge.

## Scope

The neutral part must have:

- one unconstrained rectangle boss on the Front Plane, forward and blind, in millimetres, with a driving depth `D1`
- one chamfer after that boss, with one distance `D1`, or with two different distances `D1` and `D3`
- two selections: a point inside the edge, and a point inside a face that touches the edge

`D1` is measured along the normal of the selected face.
Each distance must be smaller than the block in that direction. The writer refuses every other input before it writes.

## Use

Call `write_document` as for the [measured part writer](SolidworksMeasuredPartPublication.md).
Put the creation time and the parsed [native receipt](../../../../re/solidworks/measurements/2026/ChamferDistancePairDisclosedNative01.json) in `values["solidworks_native_measurement"]`.

## Shared fields

The writer uses the reader definitions for the chamfer, its edge, its faces and its file records. It has no second list.
The constructors come from [PR #240](https://github.com/TryUniCAD/Kit/pull/240). Its separate field lists, its reader and its solid calculation were not used.

## Evidence

- Two parts equal the files that SOLIDWORKS measured, byte for byte, with stock zlib 1.3.1. One has one distance and one has two.
- Two parts with new sizes read back correctly: a side edge with one distance, and an end edge with two distances. Their native measurement is **pending**.
- Each part was generated twice with the same bytes.
- 15 refusal checks pass.

See the [field record](../../../../re/solidworks/records/ChamferWriter2026.md).

## Limits

- An offline readback is not native acceptance.
- A distance with an angle is not supported. It has no exact measured part on this branch.
- More than one edge, a block with relations or sketch sizes, and a rewrite of a chamfer part after a read are not supported.
- The [strict reader](../Inspection/Model/SolidworksGeneratedBlockSolids.md) derives the solid when all generated streams match. Use `include_brep=False` for the design alone. See [the gotcha](../../../Gotchas/Solidworks/Archive/GeneratedCirclesNeedDesignOnlyReads.md).
