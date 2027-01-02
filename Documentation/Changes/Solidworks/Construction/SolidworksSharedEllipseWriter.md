# Ellipse boss writer with shared reader fields

The SOLIDWORKS part writer can now prepare a full ellipse boss.
It takes the record layouts from the live reader, as the [circle writer](SolidworksSharedCircleWriter.md) does.

## Scope

The neutral part must have:

- one free closed ellipse on the Front Plane, in millimetres
- a centre 1 mm to 80 mm from each sketch axis
- a minor radius of 5 mm or more, a major radius of 55 mm or less, and a ratio of 1.2 to 3
- a major axis 10 to 70 degrees from the sketch X axis
- one forward blind boss, 3 mm to 55 mm deep, with one driving depth
- the configuration name `Default`

These limits are the range that the constructor was made for. The writer refuses every other input before it writes.
The ellipse has no sizes or relations in the sketch. Only the depth is a driving size.

## Use

Call `write_document` as for the [measured part writer](SolidworksMeasuredPartPublication.md).
Put the creation time and the parsed [ellipse receipt](../../../../re/solidworks/measurements/2026/SdkColdEllipseReceipt01.json) in `values["solidworks_native_measurement"]`.
[`KnownReceipts.py`](../../../../src/convert/adapters/solidworks/Core/Writing/Measured/KnownReceipts.py) binds the receipt to the two files that it measured. An edited receipt is refused.

## One path for each part type

`PlanNative` selects the planner for a line loop, a circle or an ellipse. `MakePlannedPart` selects the constructor from the plan.
The support check, the preparation and the publication use the same selection.

The constructors come from [PR #237](https://github.com/TryUniCAD/Kit/pull/237). Its field lists and its reader were not used.

## Evidence

- Two parts equal the files that SOLIDWORKS measured, byte for byte, with stock zlib 1.3.1.
- A third part with new sizes reads back correctly. Its native measurement is **pending**.
- Each part was generated twice with the same bytes.
- 11 refusal checks pass.
- With zlib-ng, all streams match but the file differs. The writer does not publish it with this receipt.

See the [field record](../../../../re/solidworks/records/EllipseBossWriter2026.md).

## Limits

- An offline readback is not native acceptance.
- The [default strict read](../Inspection/Model/SolidworksGeneratedConicSolids.md) now constructs a solid for a matching generated full ellipse. Use `include_brep=False` for design-only reads.
