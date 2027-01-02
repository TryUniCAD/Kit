# Reproducing quick-compressed SOLIDWORKS parts

A part generated with Windows Python can have a different digest on a stock zlib host even if geometry and feature history match. Use `solidworks_quick_deflate` to reproduce the quick-compressed version on either host. This setting covers raw part streams and wrapped geometry during generation, export and reconstruction.

## Usage

Pass a boolean with the [existing measurement](../../Commands/Parts/SolidworksGeneratedPartSdk.md). Use the same mode for every operation, including the initial export.

```python
from io import BytesIO

from convert import convert, open_document, write_document

values = {"solidworks_quick_deflate": True, "solidworks_native_measurement": envelope}
convert(part_path, json_path, write_values=values, allow_carrier=False)
model = open_document(json_path)
output = BytesIO()
written = write_document(
    model,
    output,
    destination_format="solidworks.sldprt",
    allow_carrier=False,
    values={**values, "final_destination": model.metadata["solidworks.part_locator"]},
)
```

With the CLI add `"solidworks_quick_deflate": true` beside `written_at` and `receipt` in the input to `--native-measurement`. Keep the receipt intact. The CLI still binds native output to its destination. Depth-edit CLI restoration uses the measured Windows location. The SDK can use an in-memory stream with the measured locator on other platforms.

Omitting both modes or setting both to false preserves the host compressor. Enabling this mode and [classic compression](SolidworksClassicDeflate.md) together fails. Non-boolean settings fail. Every changed output requires its own exact measurement. The writer never selects a mode by trying multiple digests.

## Encoding boundary

The selected encoder also applies when two nearby millimetre lengths map to
one metre word. See [the canonical comparison](../../../Gotchas/Conversion/Solidworks/Archive/EquivalentLengthsNeedSameCompressor.md).
The expanded depth scenarios request that unmeasured length through JSON
and check that the receipt fails with the output stream untouched. They
then use the same stream for the measured depth. Candidate execution is pending.

[Windows CPython 3.14.6](https://github.com/python/cpython/blob/v3.14.6/PCbuild/get_externals.bat#L58) uses zlib-ng 2.2.4. The Python encoder targets its level-one [quick strategy](https://github.com/zlib-ng/zlib-ng/blob/2.2.4/deflate_quick.c) with the default window and memory settings. It uses a [four-byte hash](https://github.com/zlib-ng/zlib-ng/blob/2.2.4/insert_string.c), [one recent start](https://github.com/zlib-ng/zlib-ng/blob/2.2.4/insert_string_tpl.h), the [window refill rules](https://github.com/zlib-ng/zlib-ng/blob/2.2.4/deflate.c#L1176-L1239) and fixed codes. See [finish and refill boundaries](../../../Gotchas/Solidworks/Compression/QuickDeflateFinishBoundary.md) and [attribution](../../../../src/convert/adapters/solidworks/Container/Classic/ZlibLicense.md). Python compression costs more time than native compression. Compatibility is bounded by the measurements below.

## Windows SDK publication on 2027-01-01

Revision `1afd20988c229c4866a162af1cd384ff21f7667d` generated six archives on Windows 11 with Python 3.13.0 and stock zlib 1.3.1. Each SHA-256 matched the corresponding output from `00821bc174b1009f2a318956dd53241210d44901` on Python 3.14.6 with 1.3.1.zlib-ng. The four depth JSON projections were identical. Only the source path changed in the two polygon projections, reflecting their different build directories.

| Part state | SHA-256 |
| --- | --- |
| SkewHost | `67c0a671254fe916f9c0d97a45bd786e32e54f7eb527c78bfe4356079a47d36a` |
| StepHost | `735b53c173fdcc039ad93873f02c23498edee2df909c83660f9b5c6c8041b282` |
| BaselineReconstruction | `32df941b3ded7b94cbd6ee4f2935331c5147569387b5b3870b9d8ac289b08999` |
| BaselineEdited | `38fe98ae5975626a6362f1a1ae72a030a7d78a18c4fdc36db64dd35938232f33` |
| HeldOutReconstruction | `0a58250e2c1aaaf717b5a6414656f622a9abba3d54ee9ca44b9120a7b04884d9` |
| HeldOutEdited | `d670154e2eca290eba02440d24b28ac1ca11f0ef390aa01c7668909fba930bfd` |

[Skew and Step](../../../../re/solidworks/measurements/2026/SdkDefaultPartZlibNgNative01.json) came from independent polygon models. The [depth pairs](../../../../re/solidworks/measurements/2026/EncoderRoundTrip) used the reconstruction requests and edited the resulting portable parameters. The six files reproduce existing evidence. There was no new SOLIDWORKS session, feature qualification, assembly writing or expansion of the measured domain. [Shared coverage](../../../../tests/Convert/Solidworks/PlainWriting/ColdQuick) requires the restored digests even when host compression differs. The merge candidate runs that suite.

## Encoder startup

The [ordinary writer import boundary](../../../Gotchas/Conversion/Runtime/OrdinaryWriterImports.md) covers quick compression too. Both explicit encoders now load with the SDK so that selecting quick compression never requires a first-use module import while preparing an archive. The default compressor and rejection of conflicting settings are unchanged.

## Paired SDK transfers

At ceffbdaf826bb0329eb46e1fa107709fe3d54a5a, Windows 11 with Python 3.13.0 and 3.14.6 reproduced Skew, Step and both reconstruction and edit pairs using quick compression. All 24 archives restored from bytes and anonymous streams matched the original six digests. All 24 direct JSON exports matched the typed writes. Across transports only source.path differed. Uses existing measurements. No new SOLIDWORKS session, independent holdout or feature qualification. Queue execution pending.

The six inputs are the [previously measured archives](#windows-sdk-publication-on-2027-01-01). The source hashes and measurement receipts were checked before transfer. The two hosts used zlib 1.3.1 and 1.3.1.zlib-ng. Each form used a strict design-only read and restored the archive at its original logical destination.
