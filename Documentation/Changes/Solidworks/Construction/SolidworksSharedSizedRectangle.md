# Sized rectangle writer with shared reader fields

The SOLIDWORKS part writer can now prepare a rectangle boss with a driving width, height and depth.
The depth can also be an equation: half of the width.

## Scope

The neutral part must have:

- one rectangle on the Front Plane, in millimetres, with its first corner on a fixed origin point
- two horizontal and two vertical relations
- the driving sizes `D1` for the width and `D2` for the height
- one forward blind boss with one depth `D1`, which is a driving size or the equation `"D1@<sketch>" / 2`

The writer refuses every other input before it writes. This includes other equations.

## Use

Call `write_document` as for the [measured part writer](SolidworksMeasuredPartPublication.md).
Put the creation time and the parsed [native receipt](../../../../re/solidworks/measurements/2026/SdkWidthDepthPreparationNative01.json) in `values["solidworks_native_measurement"]`.

## Shared fields

[`RelationFields.py`](../../../../src/convert/adapters/solidworks/Archive/Bodies/Layouts/Config/RelationFields.py) defines the equation records once. The reader and the writer both use it, so the reader can now also read these equation records in the configuration stream.
Three sketch field branches were only for saved files. They now serve both directions: point distances, sizes between two points and relations between two entities.

The constructors come from [PR #258](https://github.com/TryUniCAD/Kit/pull/258). Its separate field lists and its reader were not used.

## Evidence

- Two parts equal the files that SOLIDWORKS measured, byte for byte, with stock zlib 1.3.1. One has the equation and one does not.
- Two parts with new sizes read back correctly. Their native measurement is **pending**.
- Each part was generated twice with the same bytes.
- 11 refusal checks pass.
- With zlib-ng, the part with the equation has the same streams but the file differs. The writer does not publish it with this receipt.

See the [field record](../../../../re/solidworks/records/SizedRectangleWriter2026.md).

## Limits

- An offline readback is not native acceptance.
- The [strict reader](../Inspection/Model/SolidworksGeneratedBlockSolids.md) derives the solid when all generated streams match. Use `include_brep=False` for the design alone. See [the gotcha](../../../Gotchas/Solidworks/Archive/GeneratedCirclesNeedDesignOnlyReads.md).
