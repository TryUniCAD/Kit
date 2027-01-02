# Quarter-arc sweep writer with shared reader fields

The SOLIDWORKS part writer can now prepare one round bar: a circle that sweeps along a quarter arc.

## Scope

The neutral part must have:

- one circle on the Right Plane, with its centre on the origin and a driving diameter `D1`
- one quarter arc on the Front Plane that starts at the origin, with a driving radius `D1`
- one sweep that makes the first body from these two sketches
- a body parameter `Density` in kg/m3
- millimetres and one configuration, `Default`

The section radius must be at least 1 mm and smaller than the path radius. The path radius must be at most 150 mm.
The names of the sketches and of the sweep are free, but they must be different.
The writer refuses every other input before it writes.

## Use

Call `write_document` as for the [measured part writer](SolidworksMeasuredPartPublication.md).
Put the creation time and the parsed [native receipt](../../../../re/solidworks/measurements/2026/SdkStandardSweepReceipt01.json) in `values["solidworks_native_measurement"]`.

## Shared fields

The writer uses the reader definitions for the sweep, its path, its wire contact and its body record. It has no second list.
The constructors come from [PR #238](https://github.com/TryUniCAD/Kit/pull/238). The writer uses the shared field lists. The strict reader now reuses the quarter tube geometry.

A sweep in the neutral model now has `path_sketch_id`. Validation needs this sketch to be a different sketch in the same model.

## Evidence

- Two parts equal the files that SOLIDWORKS measured, byte for byte, with stock zlib 1.3.1.
- Two parts with new sizes, densities and names read back correctly. Their native measurement is **pending**.
- Each part was generated twice with the same bytes.
- 20 refusal checks pass.

See the [field record](../../../../re/solidworks/records/SweepWriter2026.md).

## Limits

- An offline readback is not native acceptance.
- Guide curves, twist, thin walls, a second sweep and other paths are not supported.
- The [strict reader](../Inspection/Model/SolidworksGeneratedSweepSolid.md) derives the solid and mass for an exact match. Use `include_brep=False` for the design alone. Writing a complete readback still requires an exact measurement.
