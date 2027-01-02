# Public API reference

## Purpose and import

Import the supported conversion functions from `convert`.
The distribution name is `unicad-kit`.
Public compatibility names remain lowercase.
Do not replace them with internal PascalCase function names in external callers.

## Entry points

| Callable                                           | Result                 | Purpose                                  |
| -------------------------------------------------- | ---------------------- | ---------------------------------------- |
| `available_adapters()`                             | Tuple of `AdapterInfo` | Read the installed adapter catalogue     |
| `open_document(source, **options)`                 | `CadDocument`          | Read a source without writing            |
| `write_document(document, destination, **options)` | `WriteResult`          | Write a neutral document                 |
| `convert(source, destination, **options)`          | `ConversionResult`     | Read and write through selected adapters |
| `extract_brep(source, directory, **options)`       | Tuple of paths         | Copy available B-rep payloads            |

The public package also exports `ApplicationUsabilityError`, `CarrierReason`, and `registry`.
See [package exports](../../../src/convert/__init__.py).

## Input and destination types

Sources accept paths, bytes, bytearrays, and compatible readable streams.
Destinations accept paths and compatible writable streams.
`extract_brep` additionally accepts an existing `CadDocument`.
Its destination is a directory path.

Use explicit format identifiers for streams without a usable filename.
Match text or binary stream behavior to the selected adapter.
The [type contract](../../../src/convert/adapters/base/ContractTypes.py) defines the accepted interfaces.

## Inspect saved SOLIDWORKS drawing sheets

Pass immutable drawing bytes to `convert.adapters.solidworks.SheetInventory.InspectSheets.InspectSheets`.
The [drawing inventory](../../Changes/Solidworks/Inspection/Drawings/SolidworksSheetInventory.md) returns the source digest, current sheet, named sheets, paper sizes, sheet scales and model references for the documented 2026 profile.
Each view reports its referenced configuration name in `Description` and its model-local number in `ConfigId`. Several views can share that number.
Each sheet's `FormatPath` is the saved external sheet format reference or `None`.
For a [checked part directory](../../Changes/Solidworks/Inspection/Drawings/SolidworksDrawingReferences.md), pass the same bytes to `convert.adapters.solidworks.SheetInventory.InspectLinks.InspectLinks`.
Its `Inventory` retains those sheets. Each entry in `Parts` lists its full saved path and all associated sheet and view owners. This additional check requires a native external part directory.
Treat each indexed path as untrusted text. The reader opens no linked models. Drawing conversion remains unavailable.

## Conversion options

| Keyword                | Default | Meaning                                           |
| ---------------------- | ------- | ------------------------------------------------- |
| `source_format`        | `None`  | Explicit reader identifier                        |
| `destination_format`   | `None`  | Explicit writer identifier                        |
| `configuration`        | `None`  | Configuration passed to reader and writer options |
| `include_brep`         | `True`  | Request B-rep information from the reader         |
| `include_tessellation` | `True`  | Request mesh information from the reader          |
| `strict`               | `True`  | Reader validation policy                          |
| `overwrite`            | `False` | Permit replacement of existing output             |
| `allow_carrier`        | `True`  | Permit carriers subject to registry policy        |
| `write_values`         | `None`  | Adapter-specific writer values                    |

These keyword defaults describe `convert`.
Reader strictness and writer usability policy are independent.
The public API translates `allow_carrier` into writer values.
`WriteOptions` does not have an `allow_carrier` constructor field.

For a [generated rectangular join](../../Changes/Commands/Parts/SolidworksJoinedEdits.md),
use `ProjectJoined`, `EditJoinedPart`, `PreviewJoined` and `RestoreJoined` from
`convert.api.EditJoinedPart`. Pass absolute depths by parameter ID and optional
four-coordinate bounds by sketch ID, in millimetres. This edits the portable
design and previews its solid. It does not publish an edited part.

For [measured SOLIDWORKS part interchange](../../Changes/Solidworks/Construction/MeasuredPartSdk.md), pass the exact envelope in `write_values["solidworks_native_measurement"]`.
The SDK uses strict reads for this route. Specify `destination_format` for streams.
The export result contains the portable model. The return result contains the regenerated native readback.

For SOLIDWORKS assemblies, `include_tessellation=False` omits meshes and their
definition links from the returned assembly and its linked documents.
Component source resolution and its diagnostics remain available.
See [assembly tessellation control](../../Changes/Solidworks/Inspection/Assemblies/SolidworksAssemblyTessellation.md).

When multiple components have the same filename and configuration,
[nested mate ownership](../../Changes/Solidworks/Inspection/Assemblies/NestedMateOwners.md)
also depends on the parent's occurrence records. Strict reads reject
ambiguous mappings. With `strict=False`, check for
`sldasm.nested_mates_unmapped` before using the returned mate set.

Use the [expanded instance paths](../../Changes/Solidworks/Inspection/Assemblies/SolidworksExpandedPaths.md)
in `flattened_occurrences` and `flattened_mate_occurrences` to distinguish
placements when component names overlap numbered display labels.

The [nested mate reader](../../Changes/Solidworks/Inspection/Assemblies/NestedMateSources.md)
uses the linked assembly revision. An explicit configuration must match the
saved root. On partial reads, inspect `sldasm.nested_mates_missing` and
`sldasm.nested_mates_unmapped` before using the parent mate list.
An [ambiguous child occurrence](../../Changes/Solidworks/Inspection/Assemblies/NestedMatePaths.md) omits that child's complete mate set from a partial read. The diagnostic can also include `sldasm.component_decode_failed` when the child loads as a linked document.
A strict read still rejects the collision.

## Options by operation

| Operation            | Accepted keyword options                                                                  |
| -------------------- | ----------------------------------------------------------------------------------------- |
| `open_document`      | `source_format`, `configuration`, `include_brep`, `include_tessellation`, `strict`        |
| `write_document`     | `destination_format`, `configuration`, `overwrite`, `validate`, `allow_carrier`, `values` |
| `extract_brep`       | `source_format`, `overwrite`                                                              |
| `available_adapters` | None                                                                                      |

Shared options retain the defaults in the conversion table.
`write_document` uses `validate=True` and `values=None`.
Its mapping keyword is `values`, not `write_values`.
For a [typed measured SOLIDWORKS part](../../Changes/Solidworks/Construction/MeasuredDocumentWrites.md),
keep validation enabled and supply the envelope in `values["solidworks_native_measurement"]`.
Native stream output also needs `values["final_destination"]`.
`convert` always constructs writer options with validation enabled.

[Straight slot previews](../../Changes/Solidworks/Inspection/Parts/Curves/StraightSlotPreviews.md) use `PreviewSlot` and `StraightSlot` from `convert.api.PreviewSlot`. Give the starting centre, width, length and depth in millimetres and heading in radians. Use `LengthMode="centers"` to hold centre spacing or `LengthMode="overall"` to hold the outside length. The resulting sketch and blind solid describe authored geometry only.

[Straight slot documents](../../Changes/Solidworks/Inspection/Parts/Curves/StraightSlotDocuments.md) retain those dimensions and the length convention in Kit JSON. Import `SlotDocument`, `ReadSlotDesign` and `EditSlot` from `convert.api.SlotDocument`. The edit operation verifies the source graph and retains its full or design-only projection.

For [generated capsule bosses](../../Changes/Solidworks/Inspection/Parts/Curves/GeneratedCapsuleSolids.md), `open_document` returns the ordered closed sketch, forward depth in millimetres and six-face solid. Set `include_brep=False` to omit the solid. Both read modes verify every logical stream. Arbitrary mixed profiles and public capsule writing remain outside this path.

For [generated offset-plane bosses](../../Changes/Solidworks/Inspection/Parts/Curves/PrincipalOffsetSolids.md), use `open_document` to read the signed datum and its positive D1 distance, radius and extrusion depth. The default read derives the translated cylinder. Use `include_brep=False` for the same verified history without body geometry.

On these offset parts, [edit the three lengths](../../Changes/Commands/Parts/SolidworksOffsetEdits.md) in millimetres with `EditPartSizes`. Use `SetOffsetSide` from `convert.api.SetOffsetSide` to choose which side of the principal plane carries the boss. Both return editable JSON models. Use `PreviewPart` for the resulting solid. These operations do not write a part file.

For [generated one-sided revolutions](../../Changes/Solidworks/Inspection/Parts/Curves/PrincipalRevolveSolids.md), `open_document` follows the signed sketch plane, construction axis and angle to recover an analytic solid. Use `include_brep=False` for the same design history without the solid. This read path does not qualify a new native write.

For these generated revolutions, [pass the single D1 parameter ID and positive radians](../../Changes/Commands/Parts/SolidworksRevolveEdits.md) to `EditPartSizes` on a complete read or a previously edited projection. Save that result as editable JSON and call `PreviewPart` for separate solid geometry.

For [generated SOLIDWORKS parts](../../Changes/Commands/Parts/SolidworksGeneratedPartSdk.md), pass `solidworks_native_measurement` in the writer mapping.
Measured part export uses a strict design-only read. To export a typed document, open the part with `include_brep=False`.
Use an empty seekable text or binary stream at position zero for measured JSON output. On input, repeated or conflicting fields cannot replace the original part metadata.
Use `EditPartSizes` from `convert.api.EditPartSizes` to change independent drivers of the portable projection.
Call [`PreviewPart`](../../Changes/Commands/Parts/SolidworksPartEditPreviews.md) from `convert.api.PreviewPart` on that projection for regenerated solids and body measures. Previewing a change leaves native write and measurement requirements intact.
On a generated Front Plane boss, [`EditBossProfile`](../../Changes/Commands/Parts/SolidworksConicProfiles.md) from `convert.api.EditBossProfile` moves or resizes a circle and selects its radial driving convention, or updates a full ellipse with its signed major axis and semiaxes.
On a measured, anchored Front Plane rectangle, [`SetDepthLink`](../../Changes/Commands/Parts/SolidworksDepthLink.md) from `convert.api.SetDepthLink` links the boss depth to half the width or retains the current depth as an independent size.
For a generated block with one edge chamfer, [`SetChamferPair`](../../Changes/Commands/Parts/SolidworksChamferPairs.md) from `convert.api.SetChamferPair` adds or removes the second distance. Pass an explicit boolean to retain or switch the first distance face. Read the updated driver IDs from the returned feature before further edits.
Native output requires exact evidence for the requested result even after a valid edit.
Set [`solidworks_classic_deflate`](../../Changes/Solidworks/Construction/SolidworksClassicDeflate.md) to `True` alongside the measurement to request classic compression of both outer and nested streams.
For Windows quick-compressed measurements, use [`solidworks_quick_deflate`](../../Changes/Solidworks/Construction/SolidworksQuickDeflate.md) instead.
Keep the same mode for export and reconstruction. Both flags default to false, which retains host compression. Enabling both is invalid.

## Results

`ConversionResult` contains `document`, `output`, `source_format`, and `destination_format`.
It exposes the writer's transfers, losses, requirements, and usability predicates through properties.
`WriteResult` describes the write directly.
A stream destination normally has no output path.

Read [result evaluation](../../Tasks/InspectResult.md) before interpreting the attestation.
The JSON adapter's usability flags apply to interchange JSON.
They do not claim native CAD application support for JSON.

## Errors and effects

| Failure                         | Public behavior                                   |
| ------------------------------- | ------------------------------------------------- |
| Existing destination            | `FileExistsError` unless replacement is permitted |
| Missing or ambiguous adapter    | Registry selection error                          |
| Invalid input or model          | Reader or model validation error                  |
| Unqualified source evidence     | `ValueError` before destination mutation          |
| Dropped capability              | Capability-loss error                             |
| Unacceptable output attestation | `ApplicationUsabilityError`                       |
| Incorrect returned stream count | `OSError` with partial stream effects possible    |
| Later B-rep extraction failure  | Earlier payload files can remain                  |

Path writes use staging and attempt rollback.
Some backup failures can lose existing targets despite exception handling.
Keep independent backups before replacing files.
If a stream's `write()` returns `None`, the final count check does not run.
Verify output independently when the stream cannot report an accurate count.
Stream writes and payload extraction have different failure boundaries.
See [engine behavior](../Architecture/Engine.md) and [error recovery](../../Tasks/Troubleshoot.md).

Successful reading does not qualify a document for writing.
SOLIDWORKS exports reject fallback or unframed sketch supports and unresolved inch dimensions or equation dependencies.
Research-marked documents also remain ineligible for output.
These checks apply to registry writes, direct adapters, nested documents, and persisted interchange input.
Setting `validate=False` or allowing carriers does not remove these checks.
See [the sketch support gate](../../Changes/Research/SolidWorksSupportWriteGate.md).

## Adapter author contracts

Adapters implement the [reader and writer protocols](../../../src/convert/adapters/base/AdapterProtocols.py).
`ProbeResult` identifies a format, confidence, and reason.
`ReadOptions` and `WriteOptions` are separate records.
Writer results must account for source capabilities and report usable output truthfully.

## Task examples

- [Convert a document](../../Tasks/ConvertDocument.md)
- [Read and write a neutral document](../../Tasks/ReadWrite.md)
- [Extract B-rep payloads](../../Tasks/ExtractGeometry.md)
- [Inspect registered formats](../../Tasks/SelectFormat.md)

## Owning sources

- [Exact public signatures](../../../src/convert/api/__init__.py)
- [Read options](../../../src/convert/adapters/base/ReadOptions.py)
- [Write options](../../../src/convert/adapters/base/WriteOptions.py)
- [Conversion result](../../../src/convert/engine/EngineResult.py)
- [Writer result](../../../src/convert/adapters/base/WriteResult.py)
