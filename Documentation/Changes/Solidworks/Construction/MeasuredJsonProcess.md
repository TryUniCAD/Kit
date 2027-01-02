# Restore measured SOLIDWORKS parts in a fresh process

A process that receives only Kit JSON can now reconstruct the supported part without opening a configuration resource. The writer still derives the geometry from its model, rebuilds the native state for comparison and requires an exact measurement for the output. The [measured document API](MeasuredDocumentWrites.md) and its options are unchanged.

For an editable export use `write_document` with `destination_format="interchange.json"`, `allow_carrier=False` and the matching `solidworks_native_measurement` value. Transfer the resulting JSON, measurement envelope and original output locator to the new process. For a stream use `final_destination` and `destination_format="solidworks.sldprt"`. On Windows the final file path itself must match the measurement. Use the same compression runtime.

The full strict reader document can contain source bytes used for comparison. An editable projection omits these bytes. An ordinary JSON write without a measurement still refuses a native-only feature. [First readback](../../../Gotchas/Conversion/Solidworks/Readers/Measurement/FirstJsonReadback.md) explains why a successful read followed by a write in one interpreter could hide this failure.

## Format contract

The [reader](../../../../src/convert/adapters/solidworks/Config/RootLayout.py) builds three successive scopes of the [checked configuration grammar](../../../../src/convert/adapters/solidworks/Config/RootLayout.json) from fresh declarations adapted from [the earlier rules](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/src/convert/adapters/solidworks/Config/RootRules.py). It keeps the root, material and atom tables separate, including the repeated guard sequence and the legacy overrides. The JSON file remains a reference for research and schema comparison. No captured field program or part payload supplies the output.

## Verification

Windows SDK bea4aae43f2110a209d260394c40212a46bb223f exported editable Skew and Step documents with Python 3.13.0 and 3.14.6. A second interpreter for each runtime reconstructed the native files from JSON and matching measurements. All four SHA-256 digests matched their original files and published receipts. The JSON carried no binary fields. The SDK reported no drops. No new SOLIDWORKS session, independent holdout or native qualification.

| Windows Python | Design | Part bytes | Part SHA-256 | JSON SHA-256 |
| --- | --- | ---: | --- | --- |
| 3.13.0 | Skew | 8094 | `3ea9168896f2ee4d3a7af9fcc7a83d6393aa3f2edcbbf3497f8126c99cffd4f2` | `1b069e9d27cfcde810c4d8a953bb323cfd374fedbd2a711e98d42b3902f89e13` |
| 3.13.0 | Step | 8180 | `ea4a082cf2a8374147728733ff499b24c546ff056b6c57bc6ec60dac0eaaad47` | `24cb72846715306e4e2186a6536989b037a8aa6a39bdb36e55a36e27c28d398d` |
| 3.14.6 | Skew | 9289 | `67c0a671254fe916f9c0d97a45bd786e32e54f7eb527c78bfe4356079a47d36a` | `f2a145c49f9646b49c5cf444a7b8a3d2e84d0e36bef3f91ce54f526f2abaa165` |
| 3.14.6 | Step | 9395 | `735b53c173fdcc039ad93873f02c23498edee2df909c83660f9b5c6c8041b282` | `91442d640c366353718a24a663d667c902640da9fa5c63c140aa26ab081f9d46` |

The existing measurements cover [zlib 1.3.1](../../../../re/solidworks/measurements/2026/SdkDefaultPartNative01.json) and [zlib-ng](../../../../re/solidworks/measurements/2026/SdkDefaultPartZlibNgNative01.json) at timestamp 1794973072. The Windows preparation loaded the receipt blobs separately because [archive exports omit research](../../../Gotchas/Git/ArchiveExportOmitsResearch.md). A new interpreter opened the editable model and supplied its locator to the stream writer. File access during these exports was not audited.

The [integration cases](../../../../tests/Convert/Solidworks/PlainWriting/ColdProcess/) remove the source before launching [the guarded worker](../../../../re/tooling/sw2026/CheckColdPartWrite.py). They require a single staged file, zero runtime input reads and exact bytes from both streams and files. Only the parent checks the declared rules against the reference schema. The original strict route also checks four refusal pairs and the difference between measured and ordinary JSON export. Shared queue execution remains pending.

This addresses [B08-ColdProcess](../../../Maintenance/ConversionBacklog.md#b08-coldprocess) for the existing measured single-loop blind Boss. All previous restrictions on profiles, measurements, compression, configuration and source ownership still apply.
