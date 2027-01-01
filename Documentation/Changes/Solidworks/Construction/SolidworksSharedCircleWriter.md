# Circle boss writer with shared reader fields

The SOLIDWORKS part writer can now prepare a circle boss with editable sizes.
It takes the record layouts from the live reader. There is no second field list for the circle.

## Scope

The neutral part must have:

- one closed circle on the Front Plane, in millimetres
- a fixed relation on the centre of the circle
- one driving radius or diameter
- one forward blind boss with one driving depth
- one active configuration and one solid

The writer refuses every other input before it writes. This includes a reversed circle boss, another plane, a second circle and a free centre.

## Use

Call `write_document` as for the [measured part writer](SolidworksMeasuredPartPublication.md).
Put the creation time and the parsed [circle receipt](../../../../re/solidworks/measurements/2026/SdkCircleNative01.json) in `values["solidworks_native_measurement"]`.
The writer publishes only the exact file in the receipt. A size that is not in the receipt is refused.

## Shared fields

[`WrittenLayouts.py`](../../../../src/convert/adapters/solidworks/Archive/Bodies/Layouts/Resolved/Written/WrittenLayouts.py) names the reader classes that the writer may use.
`AdmitLayouts` copies their field rows and stops if the reader has no definition.
Three sketch field branches were only for saved files. They now serve the reader and the writer: arcs, sketch radial sizes and the handle to an entity.
The strict reader for files without a saved body uses the same tables, so it also reads these circle parts.

The constructors come from [PR #239](https://github.com/TryUniCAD/Kit/pull/239). Its separate field lists and its reader were not used.

## Evidence

- Two parts equal the files that SOLIDWORKS measured, byte for byte, with stock zlib 1.3.1.
- A third part with new sizes reads back correctly. Its native measurement is **pending**.
- Each part was generated twice with the same bytes.
- 11 refusal checks pass, and an existing file is not changed.
- With zlib-ng, all ten streams match but the file differs. The writer does not publish it with this receipt.

See the [field record](../../../../re/solidworks/records/CircleBossWriter2026.md), the [coverage table](../../../Reference/Research/SolidworksWriterCoverage.md) and the [measurement requests](../../../../re/solidworks/measurements/2026/PartWriterRequests.json).

## Limits

- An offline readback is not native acceptance.
- The default strict read of a generated circle fails, because Kit makes no analytic solid for it. Use `include_brep=False`. See [the gotcha](../../../Gotchas/Solidworks/Archive/GeneratedCirclesNeedDesignOnlyReads.md).
- The public reader reports the boss as `join` and does not show the fixed centre relation. A model that was read back can therefore not be written again.
