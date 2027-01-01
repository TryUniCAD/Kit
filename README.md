<!--
SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin

This SPDX license identifier and copyright notice must not be
removed, altered, or obscured. Doing so is a material breach of
the PolyForm Strict License 1.0.0 and voids all licenses granted
to you under it immediately and permanently.
-->

<p align="center">
  <img alt="banner" src="https://github.com/TryParashell/Kit/blob/e93626c79ab6667753f9fccfe4d7c5245cbc457b/files/Banner.png">
</p>

# Kit

Kit by Parashell is a source-available CAD interchange SDK for translating geometry, feature trees, assemblies and more between proprietary formats.

## Current CAD support

Kit has registered adapters for SOLIDWORKS, FreeCAD, CATIA V5 and Fusion,
plus neutral Kit JSON interchange. Coverage depends on the format, feature
family and saved-file version; registration does not imply complete native
translation. Parashell does not yet have a separate public format adapter.

## _Planned_ (in-order)

1. Fusion (full translation)
2. CATIA (broader native support)
3. NX
4. Rhino
5. Creo
6. AutoCAD

## Supported formats

| Format     | Suffixes                  | Registered adapters and limits                                         |
| ---------- | ------------------------- | ---------------------------------------------------------------------- |
| SOLIDWORKS | `.SLDPRT`, `.SLDASM`      | Reader and writer; qualified subsets of native features and assemblies |
| FreeCAD    | `.FCStd`                  | Reader and writer; coverage varies by feature and assembly structure   |
| CATIA V5   | `.CATPart`, `.CATProduct` | Reader and writer; partial projection and constrained output           |
| Fusion     | `.f3d`                    | Partial reader; no registered native writer                            |
| Kit JSON   | `.json`                   | Reader and writer for the neutral `CadDocument`                        |

Kit adapters run without requiring CAD software. Fusion's reader
requires explicit opt-in to the partial history and geometry projection.
[Fusion reader usage](re/Fusion/README.md#public-sdk-reader)

Fusion projects qualified history, parameters, sketches, selected feature solids
and local assemblies. Open a file with `open_document("part.f3d", strict=False)`
from `convert`; broader history replay and strict translation remain open.
See the [coverage roadmap](Roadmap.md) and
[SOLIDWORKS corpus evidence](re/solidworks/CorpusCoverage.md) for verification limits.

## Unmerged development

Selected open work as of **2027-01-01** is listed below. These PRs include stacked
dependencies and are not a claim of merged support or general native acceptance.
Follow each PR for its current scope, evidence and remaining gates.

| Area                                   | Open work                                                                                                                                                                                                                                                                                                                                                                                                    |
| -------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| SOLIDWORKS native part writing         | Reader-derived circle, ellipse and sized rectangle writers, followed by cut, chamfer, sweep and additional candidates: [#811](https://github.com/TryUniCAD/Kit/pull/811), [#1003](https://github.com/TryUniCAD/Kit/pull/1003), [#975](https://github.com/TryUniCAD/Kit/pull/975). Publication remains restricted by native receipts; pending candidates are not qualified output.                            |
| Generated part interchange and editing | Kit JSON round trips, retained measurements and Python SDK driving edits: [#976](https://github.com/TryUniCAD/Kit/pull/976), [#985](https://github.com/TryUniCAD/Kit/pull/985), [#987](https://github.com/TryUniCAD/Kit/pull/987). Later layers add bounded solid reconstruction and geometry previews: [#993](https://github.com/TryUniCAD/Kit/pull/993)–[#999](https://github.com/TryUniCAD/Kit/pull/999). |
| SOLIDWORKS assemblies                  | Preserve distinct occurrence IDs when display names overlap and bind nested mates to linked assembly revisions: [#1000](https://github.com/TryUniCAD/Kit/pull/1000), [#1001](https://github.com/TryUniCAD/Kit/pull/1001).                                                                                                                                                                                    |
| SOLIDWORKS drawing inspection          | Saved sheet and model-view reference inventory: [#1002](https://github.com/TryUniCAD/Kit/pull/1002). Metadata inspection does not add drawing conversion or writer support.                                                                                                                                                                                                                                  |
| Research and qualification             | Research automation consolidation, composed-design qualification and bounded supervisor recovery: [#600](https://github.com/TryUniCAD/Kit/pull/600), [#972](https://github.com/TryUniCAD/Kit/pull/972), [#974](https://github.com/TryUniCAD/Kit/pull/974). Paired SOLIDWORKS/Fusion evidence work remains separately qualified: [#971](https://github.com/TryUniCAD/Kit/pull/971).                           |

The [open PR list](https://github.com/TryUniCAD/Kit/pulls) includes further reader,
research, validation and maintenance changes.

## Architecture

Every conversion follows one route:

```text
source file -> reader adapter -> CadDocument -> writer adapter -> destination file
```

## Converting

`convert(source, destination)` reads the source, builds a `CadDocument`, and writes the destination format inferred from its suffix:

```python
from convert import convert

result = convert("bracket.SLDPRT", "bracket.FCStd")
```

The returned `ConversionResult` carries the document, the write result, and the attestation describing which capabilities survived the round trip.

### Default reversible swaps

Conversions allow a reversible carrier result by default (`allow_carrier=True`).
Preserved source data does not by itself establish that the destination
application can load or edit the result. Inspect the returned attestation.

### Strict mode

Pass `allow_carrier=False` to refuse a carrier result. The write then fails with
`ApplicationUsabilityError` unless the attestation reports the output as application usable and
vendor loadable, with nothing dropped and no unmet requirements:

```python
result = convert("bracket.SLDPRT", "bracket.FCStd", allow_carrier=False)
```

## Decoding and research

The [Fusion feature index](re/Fusion/README.md) links supported variants to
decoder code and focused tests. The [research workspace](re/README.md) records
native-format findings and reproduction steps.

The [deterministic decoding map](re/DeterministicDecoding.md) and
[automation plan](re/AutomationPlan.md) distinguish implemented decoding and
offline tools from planned orchestration. Stage caching, timings, graph alignment,
failure reduction and [offline experiments](tools/Decoding/Experiments/Readme.md)
support research; their results do not establish native loadability or complete
translation.

## Distribution

Kit is source-available under the PolyForm Strict License 1.0.0
