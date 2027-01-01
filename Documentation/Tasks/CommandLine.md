# Use the Kit command line

## Purpose

Convert CAD files without writing Python.
Inspect decoded records when developing an adapter or researching a format.

## Before you start

For a guided exercise, [convert a sample part and retry a refused write](FirstConversion.md).
For your own file, preserve the original and choose an unused destination.

Install `uv`. From the root of a Kit checkout, install the isolated tool.

```sh
uv tool install --python 3.14 .
kit --version
```

The package minimum is Python 3.11.
Use Python 3.14 for the sample conversion, SDK geometry validation, Fusion stream extraction and Fusion native inspection.
Container inventory also works on older supported interpreters.

Run `uv tool list --show-python --show-paths` to check the interpreter and executable.
If `kit` is missing from `PATH`, use the displayed executable path.
To update your shell configuration, run `uv tool update-shell` and open a new terminal.
If you intend to replace an older tool installation, run `uv tool install --reinstall --python 3.14 .` from the checkout.
The isolated tool does not install SDK imports into your application environment.

For a published release containing this interface, use `uv tool install --python 3.14 unicad-kit`.
For a [repository environment](Install.md), replace `kit` with `uv run --frozen --no-default-groups kit`.
The full CLI module command is `uv run --frozen --no-default-groups python -m KitCli`.
`uv run --frozen --no-default-groups python -m convert` supports SDK formats, decoding and conversion.
Use `kit research` or `python -m KitCli research` for research commands.
The examples below assume the installed tool is on `PATH`.

## Find a format

List installed readers and writers before selecting a conversion:

```sh
kit formats
kit formats --json
```

Select one primary identifier or alias to inspect its registry entry.
Try `kit formats solidworks.sldasm` or `kit formats solidworks.sldasm --json`.

Without a selection, `read` and `write` describe each primary identifier.
With a selection, the flags apply to the exact identifier or alias you requested.
The assembly query returns `solidworks.sldprt` as the primary identifier, with `read` true and `write` false.
The adapter still lists `.sldprt` under `write_extensions` because it has a bounded part writer.
The empty `write_aliases` list excludes assembly output.

The [support matrix](../Reference/Operations/SupportMatrix.md#registered-readers-and-writers) lists the aliases and extensions for each direction.
When both directions share the same lists, JSON omits the separate writer fields.
Text output includes aliases and a reminder that registration does not qualify a conversion.
JSON output retains its list shape, containing one entry for a matching selection.
An unknown identifier exits with status `1` and directs you to `kit formats`.
Matching uses the registry's case-insensitive identifier and alias rules, rather than filename suffixes.

Expected result: registered input and output identifiers, with their separate suffix and alias limits.
Use [format selection](SelectFormat.md) and the adapter references to check feature and version limits.
Discovery does not verify native opening, editing or rebuilding.

## Convert a file

Supply a real source named `model.f3d` with features supported by the SDK before running this example.
The destination `model.json` must be unused.

```sh
kit formats
kit convert model.f3d model.json
```

The source reader is selected from the content and filename.
The destination suffix selects the writer.
If the suffix does not identify one writer, run `kit formats` to find the intended writer.
Choose a destination with a suffix that the writer accepts.
If multiple writers use that suffix, supply the writer identifier with `--to FORMAT`.
The selected writer must accept the path. Kit JSON requires a `.json` destination.

For explicit selection, use a second unused destination named `explicit.json`.
Run `kit convert model.f3d explicit.json --from fusion.f3d --to interchange.json --json`.
The terminal shows the JSON report. The file contains the model.
See [how to read the report](InspectResult.md#read-a-terminal-report).

`kit formats --json` lists format identifiers, aliases, suffixes, and independent read/write availability.
The SOLIDWORKS entry includes bounded `.SLDPRT` writing. `.SLDASM` remains read-only.
For eligible part output, supply the matching offline measurement with `--native-measurement RECEIPT`.
Fusion CLI writes require an [exact Fusion receipt](../Changes/Fusion/Adapter/NativeEvidence/FusionMeasuredPublication.md).
The current receipt covers a constrained cuboid and must match the full output archive.
See the [measured part publication requirements](../Changes/Solidworks/Construction/SolidworksMeasuredPartPublication.md).
The [measured cold-read part route](../Changes/Commands/Parts/SolidworksColdReadParity.md) also accepts eligible `.SLDPRT` sources through complete independent regeneration, source-document equality and exact output receipt matching. Its source-native records remain subject to that writer qualification; other routes retain the generic portable guards below.
Format registration does not establish complete feature coverage.

For a Kit-generated ordinary part with an exact source measurement, use the [measured JSON workflow](../Changes/Commands/Parts/SolidworksMeasuredJson.md).
The first command verifies the source through the part writer before exporting editable Kit JSON.
The second command requires the measurement for the requested native output.
Keep the original measured basename and self locator for an unchanged part.

Choose a separate directory with unused output names for this example.
Supply `Source.SLDPRT` and a trusted `Measurement.json` that qualifies both operations.

1. Run `kit convert Source.SLDPRT Model.json --native-measurement Measurement.json --json`.
2. Run `kit convert Model.json 'sdk factory skew.SLDPRT' --native-measurement Measurement.json --json`.

This example uses the measured Skew profile on a non-Windows host with the matching compression runtime.
On Windows use its exact measured output path.
The JSON file carries no native archive. Without a source measurement, native-only history still blocks export.
Preserve the fields and types in the exported document when editing the driving depth. Duplicate receipt keys and ambiguous model fields prevent measured publication.

Expected result: the output file and a conversion report, or a nonzero exit with an error.
The report includes usability claims, transfers, dropped capabilities, external requirements, and writer diagnostics.
The command always uses strict reading and `allow_carrier=False`.
It also requires every capability transfer to be native; mixed transfers and intrinsic target-limitation carriers are refused before output publication.
It refuses native-only feature definitions or sketch geometry before writing, including in nested components.
Component, mate, mate-entity, sketch-entity and sketch-constraint kinds must be known nonnative values.
Native enum values, `"native"` strings and unknown kind strings are refused even when their links or geometry objects are valid.
Retained native payloads, opaque B-rep records, and explicit incomplete assembly references or transforms are also refused.
Nonempty FreeCAD `external_documents` metadata is refused because its sidecars bypass parent qualification; see [metadata sidecars](../Changes/Commands/ExternalDocumentGuard.md).
Nonempty FreeCAD `objects` metadata is also refused because text-only properties can replay a captured graph; see [captured objects](../Changes/Commands/CapturedObjectGuard.md).
Assemblies with placed instances remain inspection-only because their placement history has no qualified SDK contract; see [assembly placement](../Changes/Commands/AssemblyPlacementGuard.md).
Retained source keys and binary metadata values are refused through nested containers and embedded documents; ordinary provenance text and digests remain eligible.
Local B-rep, meshes, or bodies without a feature timeline are refused, including nested documents and local assembly geometry.
Every document requires model feature history; parameter-only and empty assembly documents remain inspection-only.
An entirely inactive timeline cannot supply that history, and standalone support planes require SDK geometry qualification; see [active history](../Changes/Commands/ActiveModelHistory.md).
Each sketch requires a reference feature, including nested sketches; see [sketch history](../Changes/Commands/SketchHistoryGuard.md).
Every sketch requires active driving dimensions, including solid profiles, and a matching SDK regeneration contract; see [model qualification](../Changes/Commands/ParametricModelGuard.md).
Definitionless operations and native, imported, or unknown feature kinds are refused; a supported sketch reference cannot substitute for a typed generator of local geometry.
Each B-rep body must link to a local design body with a typed generating final feature.
Final generators and their transitive feature dependencies must remain active; suppression in any configuration is refused conservatively for those body histories.
Creation requires validated controls and an active declared profile reference; modifiers require generated inputs, and boolean combine requires two distinct generated operands.
Creator contours currently support one finite positive-radius circle or a simple closed three/four-sided straight ring; member tags must match geometry, and more complex profiles remain inspection-only.
Geometry validation requires Python 3.14 and a matching SDK Fusion authoring or native-state regeneration contract. Generic typed histories remain inspection-only.
Strict `kit decode` also reads the bounded independently drafted two-sided circular XY family.
The source-qualified principal XZ frame is also supported after independent live and mixed-space snapshot checks.
Both taper controls, parameter owners and analytic solids remain available in its neutral inspection document.
`kit convert` still refuses this read-only family before replacing a destination.
[Source boundary and verification](../Changes/Fusion/Readers/FusionIndependentDraftReader.md)
Meshes are refused because their model has no typed ownership link to a generator; provenance and free-form ownership tags do not establish one.
Use `kit decode` or the pinned research readers to inspect those unsupported semantics.
The CLI has no option to bypass the output policy.
An unsuccessful policy check preserves an existing destination through the SDK staging boundary.
Fusion encoding refuses unsupported source attributes and source version extensions. [Fusion source extension guard](../Changes/Fusion/Adapter/Preparation/FusionSourceExtensionGuard.md)

A successful command reports writer evidence.
It does not independently verify target-application opening, editing, or rebuilding.
Use [result evaluation](InspectResult.md) for acceptance requirements.

CAUTION: `--overwrite` permits replacement of existing output files, including companion files managed by an adapter.
A bundle write refuses when an output file conflicts with a directory or an output directory conflicts with a file.
Choose a destination in a different directory to avoid a companion name conflict.

Only if replacement is intentional, run `kit convert model.f3d model.json --overwrite`.

Use `--configuration NAME` to select a named configuration.
Run `kit convert --help` for the complete option list.

## Decode and round-trip a basic Fusion cuboid

Use the [sample conversion](FirstConversion.md) for a reproducible read, model export and inspection.
The sample has one constrained rectangular sketch and one untapered solid extrusion.
For native inspection, choose an unused report path and run `kit decode edited.f3d --layer native -o NativeRecords.json`.

For the reverse direction, stop unless you have a [trusted measurement for the exact generated archive](../Changes/Fusion/Adapter/NativeEvidence/FusionMeasuredPublication.md).
The [historical sample receipts](../../re/Fusion/WriterMeasurement/README.md) cannot authorize that write.
A successful read or a matching height cannot substitute for a receipt.

Use an eligible `Candidate.f3d`, its matching `Receipt.json` and an unused `Output.f3d`.
Run `kit convert Candidate.f3d Output.f3d --native-measurement Receipt.json --json`.
Inspect the receipt binding and [verification limits](InspectResult.md).
Pass the original candidate or an eligible model to the writer. Inspection reports are never models.

### Earlier native evidence

An earlier 40 × 30 × 20 mm cuboid round-tripped byte-for-byte in fresh CLI processes.
These measurements apply only to that output. They do not qualify the sample above.

The exact 40 × 30 × 20 mm output with SHA-256 `847fd597982cd101a617cd512168d00c4357acc6d6a12d36a4bc5cc8baf8140d` also passed a controlled Fusion 2706.1.17 smoke test. Fusion opened and rebuilt the part, changed `height` from 20 to 25 mm, and rebuilt the solid from 24 to 30 cm³. Fresh reopens verified the edited and restored saves in separate processes, and independent controls passed before and after. The native summary SHA-256 is `9507be60ff6b72534c1ce62304a0a0a31820215446584a88405eda739656a2f9`.

Kit strictly reads both Fusion-resaved models at the expected heights. Ordinary `kit convert` refuses both saved variants with `UnqualifiedGeometry`. Use `kit decode` to inspect those saves and retain the original inputs. Arbitrary vendor saves, assemblies, drawings and cross-format conversion are outside this basic workflow. [Constrained sketch and cuboid format](../Changes/Fusion/FusionConstrainedRectangles.md)

### Re-encode an unchanged fixed-rectangle Fusion save

This separate SDK operation requires an admitted fixed XY cuboid saved by Fusion.
Use the [supported source profile and Python example](../Changes/Fusion/Adapter/NativeEvidence/FusionSavedCuboidReencoding.md) in an environment containing the SDK.
Keep that source separate from the sample directory. File names can differ only by case.
Inspect it first with `kit decode Edited.f3d --layer native -o SavedRecords.json`.
Choose an unused `Reencoded.f3d` destination. The SDK checks the complete typed readback before publication.
This route accepts only the original saved archive. It cannot consume edited records or model JSON.

## Prepare a Fusion circular span candidate

Use a model-authored Kit interchange JSON document containing one identity-XY circular sketch and an untapered solid extrusion. The supported extents are unequal two-sided distances, symmetric total length, and symmetric per-side distance. Supply explicit owned distance and taper parameters and the body's material and appearance through the neutral model. Symmetric extents use one distance and one shared zero taper. [Symmetric span preparation](../Changes/Fusion/Adapter/Preparation/FusionSymmetricSpanPreparation.md)

Create the `measurements` directory first. Choose an unused destination.
Run `kit prepare-fusion model.json measurements/candidate.f3d`.

The command claims a new destination and prints the candidate's SHA-256 digest and byte count as JSON. It reports `status: "prepared"`, `vendor_loadable: false`, and `application_usable: false` because Fusion acceptance still requires separate measurement. Retain the exact archive for those measurements. Running preparation again can generate a different archive.

For native material comparisons, see [Fusion color control precision](../Gotchas/Conversion/Fusion/Materials/FusionByteColorControlPrecision.md).

Add `--finish-mode direct-modern-v1` to prepare a separate document-owned body finish. The default uses a shared intrinsic appearance. The SDK entry point is `convert.adapters.Fusion.PrepareNeutral(document)`. [Separate Fusion body appearance](../Changes/Fusion/Adapter/Preparation/FusionDirectModernSpanPreparation.md) See [Fusion circular span preparation](../Changes/Fusion/Adapter/Preparation/FusionNeutralSpanPreparation.md) for the input restrictions. `kit convert` continues to use its existing writer policy.

## Publish an exactly measured Fusion circular span

Keep the original model and the exact archive retained from `prepare-fusion`.
Supply the trusted `receipt.json` and its `native-evidence` directory. Choose an unused `measured.f3d`.
Run `kit publish-fusion model.json measurements/candidate.f3d receipt.json measured.f3d --evidence native-evidence`.

The command verifies the two independent native edit and restore cycles, both controls, and the original archive digest. The separate-finish v2 contract admits the exact Blue discovery and Green holdout receipts. Each additional archive requires an independently qualified receipt. [Fusion measured span publication](../Changes/Fusion/Adapter/Publication/FusionSpanMeasuredPublication.md) [Separate-finish receipt requirements](../Changes/Fusion/Adapter/NativeEvidence/FusionDirectMeasuredPublication.md)

## Decode a file for development

Supply a real source named `part.SLDPRT` before these examples.
The neutral view works with registered readers and emits a development report.
Its `document` field contains the SDK document JSON.
The [bounded circular rim-fillet reader](../Changes/Fusion/Readers/FusionCircularRimReader.md) exposes the same strict source inspection through SDK and ordinary CLI, retaining read-only conversion refusal.
The report records `kind: "kit.decode"`, `layer`, and the explicit `partial` selection.
It is not an interchange document accepted by `kit convert`.

Run `kit decode part.SLDPRT -o decoded.json` with an unused output name.
If the report already exists, keep it and choose a new path with `-o FILE`.

For qualified XY circular NewBody extrusions, the strict reader also accepts untapered two-sided distance extents with signed offset starts.
The report preserves first/second distance, start-offset and taper parameter roles and measured solid geometry.
These documents remain inspection-only; `partial: false` does not authorize native writing or conversion.
See the [offset-start reader scope](../Changes/Fusion/Readers/FusionOffsetStartReader.md) for admission limits and evidence.

Without `-o`, the command prints JSON to standard output.
A saved decode file is written atomically and protected from replacement by default.
New files respect the process umask; replacement preserves existing permission bits.
Home-relative source and destination paths are expanded before alias validation.
The command rejects the source itself, symlink aliases, and existing hardlink aliases as destinations.

Use the container view to inspect SOLIDWORKS or Fusion archive records.

1. List streams with `kit decode part.SLDPRT --layer container`.
2. Check for `Header2` and choose an unused `header.json`.
3. If the stream exists, run `kit decode part.SLDPRT --layer container --stream Header2 -o header.json`.

The inventory includes names, offsets, sizes, and CRC values.
Fusion records also include the ZIP compression method and directory flag.
`--stream` adds the exact named payload as base64 within the JSON report.
It accepts at most 16 MiB of decoded stream data.
SOLIDWORKS container inspection limits total decoded streams to 128 MiB before each inflation.
Other read paths retain their existing SDK resource limits.
The command does not extract archive-controlled filenames onto the filesystem.

For a real `design.f3d` file, choose unused report names.
Inspect the native model with `kit decode design.f3d --layer native -o native.json`.

This view calls the production Fusion document codec and static state encoder.
It includes the supported typed entity, reference, geometry, history, and material records.
Unknown or unsupported native layouts fail explicitly.
Native structural decoding has a different coverage boundary from neutral conversion and editable output.
The native-state report is a development artifact, not an interchange document for `kit convert`.

Use `--partial` only with the neutral view for research.
Run `kit decode design.f3d --partial -o partial.json`.

This option selects `strict=False` in the reader.
Inspect the returned diagnostics and opaque payloads before interpreting the result.
A partial decode does not establish conversion support or target editability.
`--configuration` is available only for the neutral view.
`--stream` is available only for the container view.

## Deterministic research

Use [the research CLI](ResearchCommandLine.md) for PR #94 pinned readers and existing controller/supervisor commands.
Working-file inspection reports remain distinct from committed-input documents, receipts, and run summaries.

## Limits and recovery

| Condition                                                       | Behavior and action                                                     |
| --------------------------------------------------------------- | ----------------------------------------------------------------------- |
| CLI input exceeds 256 MiB                                       | Use the Python SDK with an appropriate resource policy                  |
| Argument exceeds 4096 characters or contains control characters | Supply a shorter printable argument                                     |
| Source is missing or not a regular file                         | Supply an existing file                                                 |
| Destination already exists                                      | Choose an unused destination path                                       |
| Unknown or ambiguous destination suffix or writer               | Check the writer and its suffixes with `kit formats`                    |
| Format or feature is unsupported                                | Read the format reference and retain the source for implementation work |
| Container inspection succeeds                                   | Do not infer member decoding, feature coverage, or native acceptance    |
| Fusion stream extraction or native inspection requires 3.14     | Install with `uv tool install --python 3.14 .`                          |

For example, assume `design.f3d` is a supported Fusion rectangle and `recovered.json` is unused.
If the conversion fails because the output exists or the writer selection fails, keep both original files.
Check that `interchange.json` lists `.json` for writing before you retry.

1. Run `kit formats interchange.json`.
2. Run `kit convert design.f3d recovered.json --to interchange.json --json`.

Check that the report names `interchange.json` as the destination format.
If no writer supports the intended output, stop and retain the error record.
See [destination recovery](../Changes/Commands/Publication/ConversionDestinationRecovery.md) for the diagnostic fields and verification limits.

The CLI adds no CAD application, debugger, or research runtime dependency.
It exposes existing codecs and does not implement unresolved format semantics.
Only Fusion and SOLIDWORKS currently have container views.
Only Fusion currently has the typed native view.
Source suffixes select those developer views; use `--from` when a filename has another suffix.

Exit status `0` indicates command completion, `1` indicates an operational failure, and `2` indicates invalid usage.
An interrupted command returns `130`.
Handled operational errors produce JSON on standard error. A broken output pipe returns `1` without a diagnostic.
Argument errors use the parser's usage message.
`--json` conversion reports contain no progress text on standard output.
Run `kit --help` or `kit --version` for discovery.
`--version` is a top-level option; place it before a subcommand.

See the [change record](../Changes/Commands/CommandLineInterface.md) for verification evidence and limits.

## Related information

- [Python API](../GettingStarted.md)
- [Format selection](SelectFormat.md)
- [Research tools](../Reference/Research/Tooling.md)
- [Fusion archive inspection](../Gotchas/Conversion/Fusion/FusionArchiveInspection.md)
- [Entry-point specification](https://packaging.python.org/en/latest/specifications/entry-points/)
- [Argument parsing](https://docs.python.org/3.11/library/argparse.html)
