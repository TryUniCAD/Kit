# Through-all circular cut writer with shared reader fields

The SOLIDWORKS part writer can now prepare a part with two separate blocks and one through-all circular cut. The cut removes material from only the first block.

## Scope

The neutral part must have:

- one rectangle boss on the Front Plane and one rectangle boss on the Right Plane, in millimetres, with a gap between them
- two horizontal and two vertical relations in each rectangle
- one driving depth `D1` for each boss
- one free circle on the Front Plane
- one forward through-all cut that selects the body of the first boss

The circle must be fully inside the first block, or cross only one of its sides. The writer refuses every other input before it writes.

## Use

Call `write_document` as for the [measured part writer](SolidworksMeasuredPartPublication.md).
Put the creation time and the parsed [native receipt](../../../../re/solidworks/measurements/2026/TwoStockColdNative01.json) in `values["solidworks_native_measurement"]`.
The shared check that refuses an extrusion without a depth now lets the part writer decide about a through-all cut. Other writers are unchanged.

## Shared fields

The writer uses the reader definitions for the cut `moICE_c` and the selected body `moCompSolidBody_c`. It has no second list.
The constructors come from [PR #249](https://github.com/TryUniCAD/Kit/pull/249). The writer uses the shared field lists. The strict reader adapts the pocket and notch geometry.

## Evidence

- One part equals the file that SOLIDWORKS measured, byte for byte, with stock zlib 1.3.1.
- Two parts with new sizes read back correctly: one enclosed hole and one side notch. Their native measurement is **pending**.
- Each part was generated twice with the same bytes.
- 14 refusal checks pass.

See the [field record](../../../../re/solidworks/records/ThroughCutWriter2026.md).

## Limits

- An offline readback is not native acceptance.
- A cut without a selected body, a cut from one block, and a blind cut are not supported. They have no exact measured part.
- The [strict reader](../Inspection/Model/SolidworksGeneratedCutSolids.md) derives both solids for an exact match. Use `include_brep=False` for the design alone. No raw kernel payload is available.
