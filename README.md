![UniCAD with file icons for SOLIDWORKS, Fusion, CATIA, NX, Rhino, Creo, and AutoCAD](Documentation/Banner.png)

# Kit

Kit is a Python SDK and command-line tool for CAD interchange without requiring CAD software.
Readers build a neutral `CadDocument`; writers generate target files and report how source information was represented.

[Documentation](Documentation/Index.md) · [Getting started](Documentation/GettingStarted.md) · [Roadmap](Roadmap.md) · [Wiki](https://github.com/TryUniCAD/Kit/wiki)

## Feature progress

[![SOLIDWORKS feature progress](https://raw.githubusercontent.com/TryUniCAD/Kit/progress-live/Solidworks.svg)](https://github.com/TryUniCAD/Kit/blob/progress-live/Features.md#solidworks)

[![Fusion feature progress](https://raw.githubusercontent.com/TryUniCAD/Kit/progress-live/Fusion.svg)](https://github.com/TryUniCAD/Kit/blob/progress-live/Features.md#fusion)

**Not completed**: implementation remains unfinished. **Complete**: marked In Progress or complete in Projects, awaiting full verification. **Verified**: full feature qualification has revision-bound evidence.

Select a bar for its feature lists. Counts cover tracked scopes, not every vendor version or conversion route.
The configured refresh interval is 15 minutes; scheduling and image caching can delay updates. Check each image's timestamp.
See [progress tracking](Documentation/Planning/ReadmeProgress.md) for status rules, setup requirements, and refresh blockers.

## Quick start

Install Git and `uv`, then install the CLI from a source checkout:

```sh
git clone https://github.com/TryUniCAD/Kit.git Kit
cd Kit
uv tool install --python 3.14 .
kit --help
kit formats
```

Python 3.14 enables the documented Fusion inspection and research paths. The package minimum is Python 3.11.
For a published release containing the CLI, use `uv tool install --python 3.14 unicad-kit`.
For repository development, follow [environment setup](Documentation/Tasks/Install.md) and use `uv run --frozen --no-default-groups kit`.

## Formats and limits

| Format               | Suffixes                  | Registration      |
| -------------------- | ------------------------- | ----------------- |
| SOLIDWORKS part      | `.SLDPRT`                 | Reader and writer |
| SOLIDWORKS assembly  | `.SLDASM`                 | Reader            |
| FreeCAD              | `.FCStd`                  | Reader and writer |
| CATIA V5             | `.CATPart`, `.CATProduct` | Reader and writer |
| Kit interchange JSON | `.json`                   | Reader and writer |
| Autodesk Fusion      | `.f3d`                    | Reader and writer |

Registration does not establish complete feature coverage or lossless conversion. Run `kit formats --json` to inspect the installed registry.

- The [SOLIDWORKS part writer](Documentation/Reference/Adapters/Solidworks.md#writing) accepts a bounded Front-plane line-loop blind boss with matching native measurement evidence. Assemblies remain read-only.
- The [Fusion adapter](Documentation/Changes/Fusion/Adapter/FusionPublicAdapter.md) accepts qualified graphs; arbitrary feature histories remain unsupported. CLI writing requires an [exact Fusion receipt](Documentation/Changes/Fusion/Adapter/NativeEvidence/FusionMeasuredPublication.md).
- Check [format selection](Documentation/Tasks/SelectFormat.md) for adapter references and [result evaluation](Documentation/Tasks/InspectResult.md) for acceptance requirements.

## Inspect and convert

Supply real source files supported by the selected reader. Replace the example paths and choose unused destinations.

```sh
kit decode part.SLDPRT -o decoded.json
kit decode model.f3d --layer native
kit convert model.f3d model.json
```

`decode` produces an inspection report. `convert` produces the selected output format; use it to create Kit interchange JSON.
The destination suffix selects the writer. Use `--from` and `--to` for explicit format selection.
CLI conversion uses strict reading and refuses inputs that fail its output policy.
For eligible native output, supply `--native-measurement RECEIPT` as described in the [command-line guide](Documentation/Tasks/CommandLine.md).
Back up existing files before using `--overwrite`; conversion can also replace managed companion files.

## Use the Python SDK

In your application project, install a published release with `uv add unicad-kit`.
To check the installation without a CAD file, [try the Kit JSON example](Documentation/GettingStarted.md#try-kit-json-without-a-cad-file).
Call `convert(source, destination)` with a real source and an unused destination.
This example requests FreeCAD output; unsupported source features can cause rejection.

```python
from convert import convert as ConvertDoc

# acceptance work must refuse preservation carriers instead of treating them as editable output
Result = ConvertDoc("bracket.SLDPRT", "bracket.FCStd", allow_carrier=False)
```

The public import is `convert`. Its default `allow_carrier=True` permits preservation results subject to registry policy.
A successful return reports writer evidence; target-application opening, editing, and rebuilding require separate acceptance evidence.
See the [SDK guide](Documentation/GettingStarted.md) and [API reference](Documentation/Reference/Overview/ApiReference.md).

## Run research workflows

From a trusted research checkout, start a catalogue or compare two folders of decoded `CadDocument` JSON:

```sh
kit run solidworks
kit run fusion
kit compare "/path/to/SolidWorksDecodes" "/path/to/FusionDecodes"
```

Saved presets take precedence. Otherwise, `kit run` selects the checkout's catalogue; `KIT_RESEARCH_CHECKOUT` can select a checkout explicitly.
Reports use fresh directories below `~/.kit`. Comparison pairs matching relative paths; set unit options when exports do not use millimetres.
Native capture and verification require configured CAD hosts. Decoded agreement alone does not establish native conversion acceptance.

For one file, supply an absolute trusted checkout path and a new run directory outside that checkout:

```sh
kit run --root CHECKOUT fusion --input model.f3d --directory ../FusionRun
```

On Windows, run from a checkout with the locked `pywin32` development extra.
See the [research CLI guide](Documentation/Tasks/ResearchCommandLine.md), [workflow commands](Documentation/Changes/Commands/Automation/AutomaticWorkflow.md), and [Windows setup](Documentation/Changes/Research/Supervisor/Cli/WindowsLauncher.md) for capture, queues, comparison, and recovery.

## Contribute

Follow the [contribution workflow](Documentation/Reference/Overview/Contributing.md) and [agent guidance](AGENTS.md).
Use the [conversion backlog](Documentation/Maintenance/ConversionBacklog.md) and [project board](https://github.com/orgs/TryUniCAD/projects/1) to check ownership and dependencies.

## License

Kit uses the [MIT License](LICENSE).
Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt.
Third-party materials retain their own licenses. See the [research artifact policy](Documentation/Reference/Research/ResearchArtifacts.md).
