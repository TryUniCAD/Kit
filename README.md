![UniCAD with file icons for SOLIDWORKS, Fusion, CATIA, NX, Rhino, Creo, and AutoCAD](Documentation/Banner.png)

# Kit

Kit is a Python SDK and command-line tool for CAD interchange without requiring CAD software.
Readers build a neutral `CadDocument`; writers generate target files and report how source information was represented.

[Documentation](Documentation/Index.md) · [Getting started](Documentation/GettingStarted.md) · [Roadmap](Roadmap.md) · [Wiki](https://github.com/TryUniCAD/Kit/wiki)

## Feature progress

On **28 December 2026**, Kit attempted to read 778 pinned files offline. Each file has one outcome.

| Result       | SOLIDWORKS |    Fusion |
| ------------ | ---------: | --------: |
| Files        |         64 |       714 |
| Strict       | 61 (95.3%) | 22 (3.1%) |
| Partial only |          2 |       675 |
| Refused      |          1 |        17 |

Strict reads use no partial fallback. All 61 strict SOLIDWORKS reads still had unresolved geometry or feature data. The 22 strict Fusion reads had no gaps reported by the reader. These rates measure this sample only.

- **SOLIDWORKS** read all 58 parts and 3 of 6 assemblies in strict mode. In a separate study of 797 saves, the parser could account for every byte of the feature stream in 270 saves, up from 226.
- **Fusion** gained six strict extrusion reads on the same corpus, up from 16 to 22. In a separate set of 18 controls, the reader handled a blind hole, a face offset, a body move and a scale in strict mode. The edited versions still needed partial reads.

Native tests also recorded successful edits and reopens for two generated SOLIDWORKS parts and six Fusion examples. [See the cases, limits and reproduction steps](Documentation/Changes/Planning/ReadmeCorpusEvidence.md).

<details>
<summary>Project status and feature lists</summary>

The December 9 charts counted 46 SOLIDWORKS and 11 Fusion scopes marked **In Progress** as complete. The [December 28 snapshot](https://github.com/TryUniCAD/Kit/blob/a9f7b9fb1968415ed1bb8872f735cc4a94c55079/Progress.json) counted only explicit completion records. Neither format had one. A feature can have working examples while its full scope remains open.

[![SOLIDWORKS feature progress](https://raw.githubusercontent.com/TryUniCAD/Kit/progress-live/Solidworks.svg)](https://github.com/TryUniCAD/Kit/blob/progress-live/Features.md#solidworks)

[![Fusion feature progress](https://raw.githubusercontent.com/TryUniCAD/Kit/progress-live/Fusion.svg)](https://github.com/TryUniCAD/Kit/blob/progress-live/Features.md#fusion)

Select a bar for its feature list. Check the timestamp because a failed [refresh](https://github.com/TryUniCAD/Kit/actions/workflows/ReadmeProgress.yml) leaves the previous figures visible. See [progress tracking](Documentation/Planning/ReadmeProgress.md) for the counting and verification rules.

</details>

## Quick start

To try a real file, [convert the sample cuboid to Kit JSON](Documentation/Tasks/FirstConversion.md).
The exercise includes a dimension check and a safe retry.

Install Git and `uv`. Clone the source into an unused directory with `git clone https://github.com/TryUniCAD/Kit.git Kit`.
Then install the CLI from the checkout.

```sh
cd Kit
uv tool install --python 3.14 .
kit --help
kit formats
```

Use Python 3.14 for the sample conversion, Fusion native inspection and research. The package minimum is Python 3.11.
For a published release containing the CLI, use `uv tool install --python 3.14 unicad-kit`.
For repository development, follow [environment setup](Documentation/Tasks/Install.md) and use `uv run --frozen --no-default-groups kit`.

## Formats and limits

| Format and suffixes                | Registration      |
| ---------------------------------- | ----------------- |
| SOLIDWORKS part `.SLDPRT`          | Reader and writer |
| SOLIDWORKS assembly `.SLDASM`      | Reader            |
| FreeCAD `.FCStd`                   | Reader and writer |
| CATIA V5 `.CATPart`, `.CATProduct` | Reader and writer |
| Kit interchange JSON `.json`       | Reader and writer |
| Autodesk Fusion `.f3d`             | Reader and writer |

Registration does not establish complete feature coverage or lossless conversion. Run `kit formats --json` to inspect the installed registry.

- The [SOLIDWORKS part writer](Documentation/Reference/Adapters/Solidworks.md#writing) accepts a bounded Front-plane line-loop blind boss with matching native measurement evidence. Assemblies remain read-only.
- The [Fusion adapter](Documentation/Changes/Fusion/Adapter/FusionPublicAdapter.md) accepts qualified graphs; arbitrary feature histories remain unsupported. CLI writing requires an [exact Fusion receipt](Documentation/Changes/Fusion/Adapter/NativeEvidence/FusionMeasuredPublication.md).
- Check [format selection](Documentation/Tasks/SelectFormat.md) for adapter references and [result evaluation](Documentation/Tasks/InspectResult.md) for acceptance requirements.

## Inspect and convert

Supply real source files supported by the selected reader. Replace the example paths and choose unused destinations.

- Inspect a part with `kit decode part.SLDPRT -o decoded.json`.
- Inspect Fusion records with `kit decode model.f3d --layer native`.
- Save an interchange model with `kit convert model.f3d model.json`.

`decode` produces an inspection report. `convert` produces the selected output format; use it to create Kit interchange JSON.
The destination suffix selects the writer. Use `--from` and `--to` for explicit format selection.
CLI conversion uses strict reading and refuses inputs that fail its output policy.
For eligible native output, supply `--native-measurement RECEIPT` as described in the [command-line guide](Documentation/Tasks/CommandLine.md).
Back up existing files before using `--overwrite`; conversion can also replace managed companion files.

## Use the Python SDK

In your application project, install a published release with `uv add unicad-kit`.
To check the installation without a CAD file, [try the Kit JSON example](Documentation/GettingStarted.md#try-kit-json-without-a-cad-file).
Call `convert(source, destination)` with a supported source and an unused destination.
To [convert the supplied cuboid](Documentation/Tasks/ConvertDocument.md), copy `edited.f3d` into an empty directory.
Use a new destination in the application environment.

```python
from convert import convert

# keep evidence for each write
Result = convert(
    "edited.f3d",
    "SdkBox.json",
    allow_carrier=False,
)
```

The public import is `convert`. Its default `allow_carrier=True` permits preservation results subject to registry policy.
A successful return reports writer evidence; target-application opening, editing, and rebuilding require separate acceptance evidence.
See the [SDK guide](Documentation/GettingStarted.md) and [API reference](Documentation/Reference/Overview/ApiReference.md).

## Run research workflows

From a trusted research checkout, start a catalogue with `kit run solidworks` or `kit run fusion`.
To compare two folders of decoded `CadDocument` JSON, use `kit compare "/path/to/SolidWorksDecodes" "/path/to/FusionDecodes"`.

Saved presets take precedence. Otherwise, `kit run` selects the checkout's catalogue; `KIT_RESEARCH_CHECKOUT` can select a checkout explicitly.
Reports use fresh directories below `~/.kit`. Comparison pairs matching relative paths; set unit options when exports do not use millimetres.
Native capture and verification require configured CAD hosts. Decoded agreement alone does not establish native conversion acceptance.

For one file, supply an absolute trusted checkout path and a new run directory outside that checkout.
Run `kit run --root CHECKOUT fusion --input model.f3d --directory ../FusionRun`.

On Windows, run from a checkout with the locked `pywin32` development extra.
See the [research CLI guide](Documentation/Tasks/ResearchCommandLine.md), [workflow commands](Documentation/Changes/Commands/Automation/AutomaticWorkflow.md), and [Windows setup](Documentation/Changes/Research/Supervisor/Cli/WindowsLauncher.md) for capture, queues, comparison, and recovery.

## Contribute

Follow the [contribution workflow](Documentation/Reference/Overview/Contributing.md) and [agent guidance](AGENTS.md).
Use the [conversion backlog](Documentation/Maintenance/ConversionBacklog.md) and [project board](https://github.com/orgs/TryUniCAD/projects/1) to check ownership and dependencies.

## License

Kit uses the [MIT License](LICENSE).
Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt.
Third-party materials retain their own licenses. See the [research artifact policy](Documentation/Reference/Research/ResearchArtifacts.md).
