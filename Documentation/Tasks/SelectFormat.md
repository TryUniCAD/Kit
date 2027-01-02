# Select a reader and writer

## Purpose

Identify an adapter before a conversion.
Use explicit format identifiers when a path or stream cannot identify the intended format.

## Before you start

- Install the [CLI tool](CommandLine.md#before-you-start) or prepare the [repository environment](Install.md).
- Identify the source file and intended output format.
- Keep the original file unchanged.

An adapter catalogue describes registration and declared capabilities.
It does not prove vendor acceptance for a particular file.

## Procedure

1. Run `kit formats` to list the registered readers and writers. Use `kit formats --json` for structured output.
   In a repository environment, replace `kit` with `uv run --frozen --no-default-groups kit`.
2. Query the exact identifier or alias with `kit formats FORMAT --json`.
   For example, run `kit formats solidworks.sldasm --json`. Expect `read` to be true and `write` to be false.
3. Check `read` for your source identifier.
4. Check `write` for your destination identifier. Use `write_extensions` when present. Otherwise, check `extensions`.
5. Check each endpoint in the [vendor version and file type table](../Reference/Operations/SupportMatrix.md#vendor-versions-and-file-types).
6. Check the source row and destination column in the [route matrix](../Reference/Operations/SupportMatrix.md#directional-route-matrix).
7. Record both identifiers, file types and application builds with the request.

Stop for an unsupported direction.
For an unverified version, obtain matching acceptance evidence before relying on the result.
For a bounded version, check the feature profile and any required measurement receipt.
For example, a SOLIDWORKS part receipt cannot qualify assembly output.

For Python integration, inspect the metadata in the environment containing the SDK.

```python
from convert import (
    available_adapters,
)

print(available_adapters())
```

Expected result: the request identifies the intended source and destination formats.
If more than one writer matches a stream, supply `destination_format` explicitly.

## Registered format identifiers

- [SOLIDWORKS parts](../Reference/Adapters/Solidworks.md) use `solidworks.sldprt` and `.SLDPRT`.
- [SOLIDWORKS assemblies](../Reference/Adapters/Solidworks.md) use `solidworks.sldasm` and `.SLDASM` for input only.
- [FreeCAD](../Reference/Adapters/Freecad.md) uses `freecad.fcstd` and `.FCStd`.
- [CATIA V5](../Reference/Adapters/Catia.md) uses `catia.v5` with `.CATPart` or `.CATProduct`.
- [Fusion](../Changes/Fusion/Adapter/FusionPublicAdapter.md) uses `fusion.f3d` and `.f3d`.
- [Kit JSON](../Reference/Adapters/Json.md) uses `interchange.json` and `.json`.

The discovery result from the installed revision takes precedence over this list.
The [registration matrix](../Reference/Operations/SupportMatrix.md#registered-readers-and-writers) separates reader and writer aliases and extensions.
For Python integrations, `available_adapters()` returns the reader metadata when an adapter has both directions.
Check the selected name with `kit formats FORMAT --json` before using it as a destination.
`AdapterInfo.version` identifies the adapter implementation version, not a supported vendor file-version range.
Capability categories do not establish complete feature semantics or editable conversion acceptance.
Use the format reference and revision-bound evidence for those claims.
Each catalogue entry has one primary `format_id` and can have additional `aliases`.
The SOLIDWORKS entry uses `solidworks.sldprt` as its primary identifier.
Its `aliases` field contains `solidworks.sldasm` for assemblies.
Discovery does not return a separate entry for that alias.
The SOLIDWORKS entry reads parts and assemblies. Its bounded writer accepts `.SLDPRT` destinations for supported parts with matching offline measurement evidence.
`.SLDASM` remains an input format. See the [measured part requirements](../Changes/Solidworks/Construction/SolidworksMeasuredPartPublication.md).
The Fusion entry is registered for reading and writing, with `f3d` as an alias.
Its strict route accepts qualified graphs, not arbitrary Fusion documents or neutral models.
`strict=False` explicitly selects the older partial reader, whose output the qualified writer refuses.
Read the [qualified Fusion contract](../Changes/Fusion/Adapter/FusionPublicAdapter.md) before selecting that route.
For qualified read-only Fusion documents, [public JSON can retain material resource folders](../Changes/Fusion/Adapter/FusionMaterialFolderJson.md).
The earlier [research import restriction](../Changes/Fusion/FusionResearchImport.md) is historical.
Use the [roadmap](../../Roadmap.md) and [backlog](../Maintenance/ConversionBacklog.md) for remaining coverage and ownership.

## Selection behavior

The registry can probe input content.
A filename suffix helps selection but does not validate the complete file.
The CLI uses the destination suffix unless you specify `--to FORMAT`.
The selected writer must accept the path.
The SDK selects the sole supporting writer when possible. For multiple matches it looks for a unique suffix match.
For streams, use `destination_format` to select the writer explicitly.

Do not rename a file to imply another format.
Do not treat a probe confidence value as a lossless-conversion result.
Use [result evaluation](InspectResult.md) after the write.

## If the task fails

| Symptom                                 | Action                                                   |
| --------------------------------------- | -------------------------------------------------------- |
| No reader matches                       | Confirm the source type and registered format identifier |
| More than one writer matches            | Set the explicit destination identifier                  |
| The suffix conflicts with content       | Obtain the correct source file                           |
| The format is research-only             | Use the documented research workflow outside production  |
| An adapter exists but rejects a feature | Record the feature and structured error                  |

Stop if the intended format has no registered production adapter.
Do not add a vendor-runtime fallback to the conversion path.

## Sources

- [Public discovery](../../src/convert/api/ApiAvailable.py)
- [Writer selection](../../src/convert/adapters/registry/RegistrySelect.py)
- [Adapter discovery](../../src/convert/adapters/registry/AdapterDiscovery.py)
