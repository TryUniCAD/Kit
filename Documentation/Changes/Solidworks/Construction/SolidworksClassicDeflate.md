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

The outer archive uses [raw DEFLATE](https://www.rfc-editor.org/rfc/rfc1951.html). Embedded geometric partitions use the [zlib wrapper](https://www.rfc-editor.org/rfc/rfc1950.html). The implementation follows [classic level-one match selection](https://github.com/madler/zlib/blob/v1.3.1/deflate.c) and [tree ordering](https://github.com/madler/zlib/blob/v1.3.1/trees.c). See the [attribution and license](../../../../src/convert/adapters/solidworks/Container/Classic/ZlibLicense.md). An isolated setting applies to one part build and resets on success or exception. The Python encoder trades speed for reproducible bytes. It targets this specific level, window and memory setting.

The [existing request inventory](../../../../re/solidworks/measurements/2026/PartWriterRequests.json) distinguishes stock and alternate compressor hashes. The [SDK integration driver](../../../../re/tooling/sw2026/CheckPartSdk.py) accepts `--classic` after the family name. The complete candidate suite exercises both modes and requires all 11 previously measured archives on the classic route, including the near-to-wide sweep edit. The other 17 examples must stay unpublished. The [offline conversion driver](../../../../re/tooling/sw2026/CheckPartConversion.py) now explicitly uses classic compression and reports the host compressor separately. Container coverage includes a multi-block archive, an empty stream and repeat default writes.

These are coverage requirements. No local test run, new native session or additional measured file is claimed. Shared candidate and fresh native acceptance remain outstanding.
