# Convert measured SOLIDWORKS parts through the Python SDK

## Purpose

Python integrators can export an editable Kit JSON model and rebuild a measured standalone part with `convert()`.
Previously the SDK passed the native read directly to the JSON writer.
The [CLI](../../Commands/Parts/SolidworksMeasuredJson.md) already checked the complete regenerated part before removing the native archive.
The SDK now uses the same export, wire comparison and restoration checks.

## Before you start

Use a Kit-generated part with one unconstrained Front Plane loop of 3 to 64 lines and one blind boss.
Obtain a trusted [measurement envelope](SolidworksMeasuredPartPublication.md) for each exact file.
Authenticate the report separately. The report is unsigned.
The compression runtime must reproduce the measured bytes. [Check the runtime in the selected Python build](../../../Gotchas/Conversion/Solidworks/Archive/WindowsPythonCompressor.md).
The JSON can disclose the original source path and embedded Windows locator.

## Rebuild a part

1. Install Kit. Import `convert` from `convert`.
2. Set `source` to the input path and `model` to an unused JSON path.
3. Set `measurement` to the parsed envelope with `written_at` and `receipt`.
4. Set `locator` to the absolute Windows path from the measured archive.
5. Set `output` to an empty, writable, seekable binary stream at position zero.
6. Run the calls below for an unchanged model.

```python
convert(
    source,
    model,
    allow_carrier=False,
    write_values={"solidworks_native_measurement": measurement},
)
convert(
    model,
    output,
    destination_format="solidworks.sldprt",
    allow_carrier=False,
    write_values={
        "solidworks_native_measurement": measurement,
        "final_destination": locator,
    },
)
```

The first call writes a typed model without the archive. The second call requires only the JSON and the measurement.
For a path destination the resolved output path determines the locator under the [standalone path rules](../../../Reference/Adapters/Solidworks.md).
See [stream and file destinations](../../../Gotchas/Conversion/Solidworks/MeasuredSdkLocator.md).
For a depth change, update both D1 and the extrusion length in millimetres. Keep the original metadata.
Use the separate edited measurement and its locator for the second call.

## Expected result and recovery

Check `dropped` on both results. The native result must report `vendor_loadable` and `application_usable`.
Compare the output digest with the measured case. JSON usability applies only to Kit JSON.
If a comparison fails, check the exact locator, save epoch, compression runtime and receipt.
For a changed or ambiguous JSON field, export again from the measured source.
Stop publication if any difference remains.

## Scope and evidence

[SDK reconstruction](../../../../tests/Convert/Solidworks/PlainWriting/ColdSdkTests.py) uses the Skew and Step measurements.
[Refusal cases](../../../../tests/Convert/Solidworks/PlainWriting/ColdSdkGuardTests.py) cover stale evidence, aliases and field collisions.
[Edit cases](../../../../tests/Convert/Solidworks/PlainWriting/ColdSdkEditTests.py) distinguish `sdk_source_refused` from `sdk_restored` with both measured digests.
Only the latter demonstrates an edit and restoration. These cases use existing observations.
The [original controls](SolidworksEncoderOracleBuild.md) predate this change.
Planning generation and the freshness check passed locally.
Windows candidate `1c01cc9d9531b7ef14c40970a6a1c3305b9f27a0` reported six passing SDK cases.
Both [Baseline](https://github.com/TryUniCAD/Kit/actions/runs/53163386635/artifacts/18411132504)
and [HeldOut](https://github.com/TryUniCAD/Kit/actions/runs/53163386635/artifacts/18411114190)
reported `sdk_restored` with the exact edited and original digests on `1.3.1.zlib-ng`.
The candidate failed the [format-neutral API requirement](../../../Gotchas/Conversion/Runtime/QualifiedSdkAdapterSelection.md).
That failure required a fresh candidate.
No new native execution, vendor-authored part, additional feature, assembly or drawing qualification is claimed.
See [B08-MeasuredPartSdk](../../../Maintenance/ConversionBacklog.md#b08-measuredpartsdk).

## Accepted SDK file conversion

[Scoped review](https://github.com/TryUniCAD/Kit/pull/979#pullrequestreview-6584674753) approved `2f75732dad4c85294ce0c832d3d782c502cede64`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53167758396) passed on `058a15ec8cf807b4b1f05c59644353968f112592`. The squash merge on main at [`058a15ec8cf807b4b1f05c59644353968f112592`](https://github.com/TryUniCAD/Kit/commit/058a15ec8cf807b4b1f05c59644353968f112592) has the same tree.
Six Windows SDK cases passed. The two edit cases reported `sdk_restored` on 1.3.1.zlib-ng. Each digest agreed with the independent measurement.

| Windows report | Edited SHA-256 | Reconstructed SHA-256 |
| --- | --- | --- |
| [Baseline](https://github.com/TryUniCAD/Kit/actions/runs/53167758396/artifacts/18412887721) | `38fe98ae5975626a6362f1a1ae72a030a7d78a18c4fdc36db64dd35938232f33` | `32df941b3ded7b94cbd6ee4f2935331c5147569387b5b3870b9d8ac289b08999` |
| [HeldOut](https://github.com/TryUniCAD/Kit/actions/runs/53167758396/artifacts/18413117061) | `d670154e2eca290eba02440d24b28ac1ca11f0ef390aa01c7668909fba930bfd` | `0a58250e2c1aaaf717b5a6414656f622a9abba3d54ee9ca44b9120a7b04884d9` |

The [API structure check](https://github.com/TryUniCAD/Kit/actions/runs/53167758396/artifacts/18412599968) and all six Linux SDK cases passed. On that host both depth profiles reported `sdk_source_refused`. They demonstrate safe refusal only. No additional native or feature qualification follows from this offline result.
