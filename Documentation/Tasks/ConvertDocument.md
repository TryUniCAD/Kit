# Convert a document

## Purpose

Read one CAD document and request an output from another adapter.
This procedure applies to Python callers of `convert`.
It includes the output checks needed before acceptance.

## Before you start

- Complete the [installation procedure](Install.md).
- Select formats with the [adapter catalogue](SelectFormat.md).
- Keep a separate copy of the original source.
- Select an unused destination path.
- Identify the configuration and required capabilities.

For a reproducible example, copy [edited.f3d](../../re/Fusion/WriterMeasurement/edited.f3d) into an empty working directory.
Use Python in your installed SDK environment. The isolated command-line tool has a separate environment.
For terminal instructions, follow the [sample CLI conversion](FirstConversion.md).

## Procedure

Request a Kit JSON model at the unused path `SdkBox.json`.

```python
from convert import convert

# keep evidence for each write
Result = convert(
    "edited.f3d",
    "SdkBox.json",
    allow_carrier=False,
)
print(Result.source_format)
print(Result.destination_format)
print(
    Result.output.bytes_written
)
```

1. Check that the formats are `fusion.f3d` and `interchange.json`.
2. Compare the printed count with the size of `SdkBox.json` in bytes.
3. Inspect `Result.output` with the [result procedure](InspectResult.md#read-a-python-result).
4. Record all capability transfers.
5. Check any required vendor acceptance evidence separately.

The saved file is an interchange model. A returned result supplies writer evidence.
For separate read and write operations, use [the same sample in the SDK](ReadWrite.md).

For another format, replace the two paths with a supported source and an unused destination.
For example, `bracket.SLDPRT` to `bracket.FCStd` requests FreeCAD output.
A file with unsupported content can fail even when its suffix has an adapter.
SOLIDWORKS fallback or unframed sketch supports prevent export, including interchange JSON.
Reading and inspection remain available. See [the support restriction](../Changes/Research/SolidWorksSupportWriteGate.md).

## Select options

- `source_format` selects the input adapter.
- `destination_format` selects the output adapter.
- `configuration` names the configuration for reading and writing.
- `strict=True` applies the reader's strict policy.
- `allow_carrier=False` applies the [writer policy](../../src/convert/adapters/base/WritePolicy.py). Inspect every transfer for carrier components.
- `write_values` passes adapter-specific values to the writer.

Keep `include_brep=True` and `include_tessellation=True` for lossless conversion.
Read filters can change the information available to the writer.
Do not claim preservation of information that you excluded during reading.

For Kit JSON input, a conversion filter can omit projected geometry.
If the filter excludes a retained B-rep or tessellation record, conversion to another format fails before publication.
Use `open_document` for a filtered inspection view, or select Kit JSON as the destination for a filtered export.
A filtered view records the omitted payload roles in `kit.filtered_payload_roles`.
Kit JSON preserves that marker when you write and reopen the view.
Reopen the original source with those geometry filters enabled before writing to another format.
[Retained records in filtered conversion](../Changes/Commands/Publication/JsonConversionPayloadIntake.md) ·
[Filtered read custody](../Changes/Commands/Publication/JsonFilteredReadCustody.md)

## Replace an existing destination

CAUTION: `overwrite=True` permits replacement of existing output files.
Preserve any required copy before you enable this option.

Use different input and output files for a conversion.
The SDK and CLI refuse paths that identify the same file, including hard links and symbolic links.
When using SDK streams, pass separate input and output objects.
If the objects use files, choose different backing files.
[Conversion source and destination aliases](../Changes/Commands/Publication/ConversionInputAliases.md) ·
[Regular file handle aliases](../Changes/Commands/Publication/RegularFileHandleAliases.md)

Use a new destination path when replacement is unnecessary.
The registry stages path output before it checks the write result.
Companion files can also form part of an output bundle.
See [write boundaries](../Reference/Architecture/Engine.md).

## If the task fails

For `ApplicationUsabilityError`, record the structured error with the [recovery procedure](Troubleshoot.md).
Do not set `allow_carrier=True` to bypass an acceptance failure.
Carrier output is not an accepted translation.
The runtime can return carrier output, but that return does not satisfy the product acceptance gate.
Keep incomplete output as diagnostic evidence and continue the implementation work.

For a filesystem error, check destination permissions, free space, and existing companion paths.
For unsupported source content, preserve the source and report its format and feature family.
For a typed SOLIDWORKS rectangle support, keep the retained source bytes with the document.
The SDK verifies the saved reference and principal datum frame before checking later writer requirements.
Neither `allow_carrier=True` nor disabled model validation qualifies an unresolved source association.
Stop before distributing an output that has no required acceptance evidence.

## Sources

- [Public conversion signature](../../src/convert/api/__init__.py)
- [Conversion option construction](../../src/convert/api/ApiConvert.py)
- [Output policy](../../src/convert/adapters/base/WritePolicy.py)
