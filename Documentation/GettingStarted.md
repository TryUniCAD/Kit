# Getting started

## Purpose

Install Kit, inspect registered formats, and evaluate a conversion from a Python application.
This guide links the shortest path from installation to result evaluation.
The complete API is in the [API reference](Reference/Overview/ApiReference.md).

## Before you start

Install `uv` and use Python 3.11 or later.
For an application project, follow [published installation](#install-a-published-release) below.
For repository development, follow [repository installation](Tasks/Install.md).
The repository procedure creates an isolated checkout with locked dependencies.
Keep the original CAD file unchanged.
Select an unused output path.

The distribution is `unicad-kit`.
The public SDK packages are `convert` and `interchange`.
For file conversion without Python, use the [command-line interface](Tasks/CommandLine.md).
The `kit` executable and `python -m KitCli` include research commands.
Use `python -m convert` for SDK format discovery, decoding and conversion.

## Install a published release

For a separate application project, install a published package from PyPI.
Use Python 3.11 or later.
Run `uv init` first if the project is new.

```sh
uv add unicad-kit
```

If no release is available, use [repository installation](Tasks/Install.md).
Run examples with `uv run python` in the installed application project.
Use the repository instructions when contributing to Kit.
See [release publishing](Changes/CommitReleases.md) for artifact and publication details.

## Check the installed package

Run these commands in the application project after installation:

```sh
uv run kit --version
uv run kit formats
```

Expected result: the commands print the package version and registered reader and writer formats.
Registration does not establish support for every feature, vendor version, or conversion direction.
Read [format selection](Tasks/SelectFormat.md) before choosing a destination.
Fusion decoding and some geometry paths require Python 3.14 despite the package's Python 3.11 minimum.
Use the [CLI prerequisites](Tasks/CommandLine.md#before-you-start) for those paths.

## Try Kit JSON without a CAD file

For a repository checkout, use the [installation check](Tasks/Install.md#verify-the-installation-with-kit-json).
For an application project, save [FirstUse.py](Examples/FirstUse.py) in a new directory inside the project.
Run these commands from that directory.

```sh
uv run python FirstUse.py
uv run kit decode Width.json -o Inspection.json
```

The script uses `from convert import convert` to save a Kit JSON document from memory.
It reports the file size and the transfer modes for the configuration and parameter.
It reopens `Width.json` with `open_document` and prints `Width 25.0 mm`.
In `Inspection.json`, check that the `document` field contains the same length and unit.
If a command fails, keep the files and follow [error recovery](Tasks/Troubleshoot.md).
Use a fresh directory for each run.

This example checks Kit JSON only. The parameter has no modeling history.
Use `kit decode` for inspection. The stricter `kit convert` command requires [model history](Tasks/CommandLine.md#convert-a-file).
The JSON transfer mode `native` describes representation in Kit JSON. It supplies no vendor acceptance evidence.

## First conversion

The example requires a real file named `bracket.SLDPRT`.
It requests FreeCAD output at `bracket.FCStd`.
The source content can exceed the implemented feature coverage.
This example is a request pattern, not a qualified sample or a guaranteed conversion.
To inspect an unsupported source, use [development decoding](Tasks/CommandLine.md#decode-a-file-for-development).

```python
from convert import convert as ConvertDoc

# the result retains writer evidence for independent acceptance checks
Result = ConvertDoc("bracket.SLDPRT", "bracket.FCStd", allow_carrier=False)
```

Expected result: a supported request returns a `ConversionResult`.
A rejected request raises an exception identifying the failed boundary.
Use [error recovery](Tasks/Troubleshoot.md) before changing options or repeating a rejected request.
The destination suffix selects the writer unless `destination_format` is supplied.
Existing destinations are protected by default.

## Evaluate the result

1. Read `Result.output`.
2. Check `Result.application_usable` and `Result.vendor_loadable`.
3. Check `Result.dropped` and `Result.requirements`.
4. Inspect `Result.transfers`.
5. Compare the required vendor evidence with the source.

See [result evaluation](Tasks/InspectResult.md) for the acceptance criteria.
Do not infer lossless output from a return value or a native mode label.

## Choose the next task

| Task                       | Guide                                             |
| -------------------------- | ------------------------------------------------- |
| Find a registered format   | [Select a format](Tasks/SelectFormat.md)          |
| Set conversion options     | [Convert a document](Tasks/ConvertDocument.md)    |
| Inspect a neutral document | [Read and write](Tasks/ReadWrite.md)              |
| Extract geometry payloads  | [Extract B-rep](Tasks/ExtractGeometry.md)         |
| Diagnose an exception      | [Error recovery](Tasks/Troubleshoot.md)           |
| Report incorrect guidance  | [Documentation feedback](Maintenance/Feedback.md) |

## Important distinctions

`strict=True` controls reader validation.
`allow_carrier=False` controls registry output policy.
These options are independent.
SOLIDWORKS-to-CATIA conversion can preserve data in a carrier without producing an editable native CATIA part.
Verify native output requirements in the target application.
The default `allow_carrier=True` does not establish native target editability.

Follow the [repository verification rules](Reference/Operations/Testing.md) for product tests.
Vendor applications are isolated validation oracles and are not production dependencies.
See [repository instructions](../AGENTS.md) and [known gotchas](Gotchas/README.md).
