# Reproducible compression for generated SOLIDWORKS parts

A native receipt covers one byte sequence. Python builds that use zlib-ng can produce different bytes for the same generated part. Request the classic level-one encoder when working with measurements made using stock zlib. Omitting the option preserves the host compressor, including when preparing new measurement requests.

## Python SDK

Use the boolean `solidworks_classic_deflate` alongside the existing native measurement. Supply it to every operation that must regenerate the classic bytes, including conversion of an existing generated part to Kit JSON.

```python
from io import BytesIO

from convert import convert, write_document

values = {
    "solidworks_classic_deflate": True,
    "solidworks_native_measurement": source_envelope,
}
result = convert(source_path, json_path, write_values=values)
target = BytesIO()
written = write_document(
    result.document,
    target,
    destination_format="solidworks.sldprt",
    values={**values, "final_destination": result.document.metadata["solidworks.part_locator"]},
    allow_carrier=False,
)
```

See the [SDK guide](../../Commands/Parts/SolidworksGeneratedPartSdk.md) for the envelope and edit contract. Use an exact result measurement for edits. Choose one compressor for reconstruction of the original projection and its edited result. This option does not transcode an existing file or permit changing its source digest.

## CLI

In the SOLIDWORKS JSON file supplied to `--native-measurement`, add `"solidworks_classic_deflate": true` alongside `written_at` and `receipt`. Keep the actual report unchanged. Kit separates this switch before applying the existing measurement checks. It does not infer a mode by trying multiple receipts. The switch is specific to SOLIDWORKS parts.

## Implementation and evidence

For a [dimension with two millimetre representations](../../../Gotchas/Conversion/Solidworks/Archive/EquivalentLengthsNeedSameCompressor.md), the encoder selection also applies to the canonical regeneration. The circle SDK integration case exercises this path with an unmeasured edit. The multi-block archive case compares the embedded partition against the corresponding raw stream, plus the stock encoder where available. Both cases await candidate execution on the revised integration.

The outer archive uses [raw DEFLATE](https://www.rfc-editor.org/rfc/rfc1951.html). Embedded geometric partitions use the [zlib wrapper](https://www.rfc-editor.org/rfc/rfc1950.html). The implementation follows [classic level-one match selection](https://github.com/madler/zlib/blob/v1.3.1/deflate.c) and [tree ordering](https://github.com/madler/zlib/blob/v1.3.1/trees.c). See the [attribution and license](../../../../src/convert/adapters/solidworks/Container/Classic/ZlibLicense.md). An isolated setting applies to one part build and resets on success or exception. The Python encoder trades speed for reproducible bytes. It targets this specific level, window and memory setting.

The [existing request inventory](../../../../re/solidworks/measurements/2026/PartWriterRequests.json) distinguishes stock and alternate compressor hashes. The [SDK integration driver](../../../../re/tooling/sw2026/CheckPartSdk.py) accepts `--classic` after the family name. The complete candidate suite exercises both modes and requires all 11 previously measured archives on the classic route, including the near-to-wide sweep edit. The other 17 examples must stay unpublished. The [offline conversion driver](../../../../re/tooling/sw2026/CheckPartConversion.py) now explicitly uses classic compression and reports the host compressor separately. Container coverage includes a multi-block archive, an empty stream and repeat default writes.

These are coverage requirements. No local test run, new native session or additional measured file is claimed. Shared candidate and fresh native acceptance remain outstanding.

## Windows SDK publication on 2027-01-01

Revision [68b883291595](https://github.com/TryUniCAD/Kit/commit/68b88329159550d83f6267e2475d5f4d813b8695) includes the [SDK through-cut change](https://github.com/TryUniCAD/Kit/commit/eeed1f80637054be59454adb6446e57cd1ce2485). On the primary Windows 11 guest, CPython 3.14.6 reported `1.3.1.zlib-ng`. The user-facing SDK publication used `solidworks_classic_deflate=True`.

Two [earlier generated sources](../../../../re/solidworks/DecodedPromotion20261127/ColdCliParity/) were converted to Kit JSON with `convert`. The other 11 publications started with independently authored models from the [family inputs](../../../../tests/Convert/Solidworks/) used by the [conversion record](../../../../re/solidworks/records/PartConversion2026.md). The public writer generated those inputs with their existing measured locators and creation times. The public converter wrote each editable projection and the SDK loaded the JSON for native publication. For the wide sweep, `EditPartSizes` changed the near sweep's diameter and radius to 11.426 and 41.297 mm, preserving the density of 1031.7. The edited model produced the exact wide archive. The cut kept two bodies and its through-all termination.

All 13 published SHA-256 values matched the respective original generated archive and passed the writer's existing [measurement gate](../../../../re/solidworks/measurements/2026/). The earlier [dc95e39219cf](https://github.com/TryUniCAD/Kit/commit/dc95e39219cf2719df06c3ba1beaba883286cbae) publication stopped on the cut at the [JSON history guard](../../../Gotchas/Conversion/Solidworks/MeasuredThroughCutJson.md). The file hashes below are the final publication. No new SOLIDWORKS session, queue result or acceptance of any other output is implied.

| Design | Bodies | Bytes | Native SHA-256 |
| --- | ---: | ---: | --- |
| Skew | 1 | 8094 | `3ea9168896f2ee4d3a7af9fcc7a83d6393aa3f2edcbbf3497f8126c99cffd4f2` |
| Step | 1 | 8180 | `ea4a082cf2a8374147728733ff499b24c546ff056b6c57bc6ec60dac0eaaad47` |
| CircleRadius | 1 | 8403 | `fac76de7a6724c18f09bd1f8a15f1a870750d716b7968cac28da2eb1565b69eb` |
| CircleDiameter | 1 | 8421 | `62a07340be437efe6464cf7e0599ffa5e1f9d208b6c8976311bfb0fe15d54b64` |
| EllipseFrontA | 1 | 8120 | `d50a60ef25042579d835586d5f3a777e84c76fd395100e8a8964bb304619e581` |
| EllipseFrontB | 1 | 8119 | `fe458bf78236bd9c3504b56e316e4b3d76e51fd095f793116c59bea9405ff996` |
| EquationDepth | 1 | 9157 | `5783b3944d76563ae8143b8789a923f1b07fb4eb94f4b59fef50b6b80ac696b6` |
| DrivingDepth | 1 | 8715 | `e1f2f33d2d4ab0d7c9b78096d1ece145a0d015444c2ad99fbac451ad56dbde56` |
| TwoStocks | 2 | 8574 | `6eca4bed5c698744cb3f33f39b1f15aebb69bedfef658060ef7c1d3a8603a508` |
| EqualDistanceEdge | 1 | 8990 | `3d550644a3c0730f3204794d923e7351a6d82c95782d4d6570ce55cf0d8ccded` |
| UnequalDistanceEdge | 1 | 9174 | `e4fdfc9bf94e51fa2d6f0e2fd69e533539ce85f71f1a6283b119648fc7e696bb` |
| SweepArcNear | 1 | 10528 | `fd2aefd501b6d3eccf6db1ca3ff927bb50eead360ba29ccc42d2e80a2e96b3ed` |
| SweepArcWide | 1 | 10526 | `e5c7565141dac97b7a7c331a9c7317a3a1bfdfc217915319ec91af18e4f8b9da` |

## Qualified SDK publication

After [moving adapter selection](https://github.com/TryUniCAD/Kit/pull/987) into the qualified conversion layer, Windows SDK publication from [00821bc174b1](https://github.com/TryUniCAD/Kit/commit/00821bc174b1009f2a318956dd53241210d44901) produced the same 13 classic digests above. The default compressor also generated six measured outputs on the same Python 3.14.6 host. These include two alternate encodings of the same polygons and two baseline and held-out pairs from [the depth edit archive](../../../../re/solidworks/measurements/2026/EncoderRoundTrip/). Reconstruct the starting part from its authoring request before exporting measured JSON. The authoring input lacks the sketch-plane evidence needed for direct measured JSON publication.

| Host compressor output | Native SHA-256 |
| --- | --- |
| [Skew](../../../../re/solidworks/measurements/2026/SdkDefaultPartZlibNgNative01.json) | `67c0a671254fe916f9c0d97a45bd786e32e54f7eb527c78bfe4356079a47d36a` |
| Step | `735b53c173fdcc039ad93873f02c23498edee2df909c83660f9b5c6c8041b282` |
| BaselineReconstruction | `32df941b3ded7b94cbd6ee4f2935331c5147569387b5b3870b9d8ac289b08999` |
| BaselineEdited | `38fe98ae5975626a6362f1a1ae72a030a7d78a18c4fdc36db64dd35938232f33` |
| HeldOutReconstruction | `0a58250e2c1aaaf717b5a6414656f622a9abba3d54ee9ca44b9120a7b04884d9` |
| HeldOutEdited | `d670154e2eca290eba02440d24b28ac1ca11f0ef390aa01c7668909fba930bfd` |

All 19 digests match existing measured outputs. These offline publications do not add new licensed observations or qualify an entire feature family.

## Compression and first writes

The [ordinary writer import rule](../../../Gotchas/Conversion/Runtime/OrdinaryWriterImports.md) covers the classic encoder as well. Loading it inside the first call to `PackStream` would read Python code during an in-memory write. The compression module now loads the encoder with the other writer dependencies. The [family driver](../../../../re/tooling/sw2026/CheckPartSdk.py) rejects file opens and directory reads during archive preparation, including the first call. For both compressor selections it compares direct and typed JSON exports separately for raw bytes and streams. [Source labels](../../../Gotchas/Conversion/Solidworks/Readers/Measurement/MeasuredSdkInputLabels.md) must be the only difference between the two input forms. Earlier publication receipts remain bound to their original revisions.

## Matched SDK exports

On 2027-01-02, [SDK `27cd4f2bcefe24c9a515d66c3f6e7c55f41d2e34`](https://github.com/TryUniCAD/Kit/commit/27cd4f2bcefe24c9a515d66c3f6e7c55f41d2e34) processed the 13 classic files from `00821bc174b1009f2a318956dd53241210d44901` on Windows with Python 3.13.0 and 3.14.6. For each file, convert raw bytes and an anonymous binary stream independently to Kit JSON. Compare each result with the typed write following a strict design-only read of the same input form. Reopen each JSON document and write the part to a new stream at its recorded final destination.

All 52 direct exports matched the paired typed exports byte for byte. All 52 restored native files reproduced their input SHA-256. For every pair, `source.path` preserved `<memory>` or `<stream>` as appropriate, and all other JSON fields matched. The prerequisite [SDK `15ac4ec442bd4a44ba27d9f56ea6ccd55537b7ad`](https://github.com/TryUniCAD/Kit/commit/15ac4ec442bd4a44ba27d9f56ea6ccd55537b7ad) produced the same 26 successful transfers with the stock host compressor on Windows Python 3.13.0. These measurements cover the 13 previously measured inputs. They provide no new SOLIDWORKS observations.

The family driver initializes [document validation and text codecs](../../../Gotchas/Conversion/Runtime/PreparationAuditImports.md) before the first in-memory write. It generates no warm-up archive. Opening a file or reading a directory during preparation still fails the check. The revised driver awaits candidate execution.
