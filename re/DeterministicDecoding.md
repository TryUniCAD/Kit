<!--
SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin

This SPDX license identifier and copyright notice must not be
removed, altered, or obscured. Doing so is a material breach of
the PolyForm Strict License 1.0.0 and voids all licenses granted
to you under it immediately and permanently.
-->

# Deterministic decoding system

[Open the Mermaid source](DeterministicDecoding.mmd). The diagram maps the
existing SDK decoding paths together with the proposed discovery, generation,
proof and recovery system in [AutomationPlan.md](AutomationPlan.md).

Blue nodes identify existing code or research tools. Amber nodes identify planned
automation and acceptance gates. Purple nodes generate hypotheses; deterministic
proofs decide whether those hypotheses survive. Red nodes handle refusal, retry,
failure or parked evidence. Solid arrows show control or data flow; dotted arrows
show evidence, dependencies or feedback. Subgraphs A–G provide navigation through
the full map.

Render the `.mmd` with a Mermaid renderer that supports the ELK layout. The full
graph is intended for zooming; its layout directive keeps the connected pipeline
and feedback paths together.

This is an architectural map, not a function-level call graph or a claim that
every format is fully decoded. Existing tools are not an implemented automated
orchestrator. The plan distinguishes implemented offline optimisation tools and
shared Fusion ownership indexes from the remaining live orchestration stages.

## Scope and boundaries

- **Production decoding:** source replay, adapter discovery and selection, all
  registered reader families, neutral projection, validation and the optional
  downstream writer boundary. CAD applications and hypothesis APIs stay outside
  this runtime path.
- **Discovery:** priority planning, controlled experiments, normalization, object
  tracing and alignment, formula search, confounding, coupling and field ownership.
- **Generation and proof:** typed readers and writers, strict neutral coverage,
  fixed-point comparison, normalized byte diagnostics, application measurements,
  dimension editing, regression and working-branch commits.
- **Operations:** oracle runners, persistent evidence, hypothesis escalation,
  F1–F12 recovery, parked-family resumption, setup and reporting.

## Current limits that matter

The registry validates every decoded `CadDocument` with `AssertValid`, including
when an adapter receives `strict=False`. Structural validity does not establish
that every source byte or feature has a neutral interpretation. The plan's
stronger strict coverage gate must not be inferred from today's `ReadOptions`
flag.

Fusion requires explicit `strict=False` opt-in. Its history, sketches, feature
definitions, solids and assemblies are qualified partial projections. Source
proof inspection is a separate operation, scoped to the source hash, selected
history and owner. Structural and observed claims are not verified coverage.
There is no registered Fusion writer; its asset codec is not a claim of complete
native parametric output.

CATIA's native part reader retains an OSMx feature graph as
`NativeFeatureDefinition`, alongside decoded planes, body aliases, payloads and
product assembly information. Keeping native evidence does not prove a fully
typed neutral feature history. The SOLIDWORKS and FreeCAD paths also retain source
evidence and diagnostics; their presence alone does not establish losslessness.

Neutral equality and export eligibility remain separate decisions. Application
loadability, body metrics, feature-tree correspondence and an editable rebuild
are separate acceptance obligations. The diagram preserves the plan's distinction
between byte diagnostics and application proof. Its tolerances and outstanding
model work require reconciliation with current code before implementation.

## Source index

| Diagram area                                  | Authoritative entry points                                                                                                                                                                                                        |
| --------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Public read and conversion                    | [ApiOpen.py](../src/convert/api/ApiOpen.py), [EngineReader.py](../src/convert/engine/EngineReader.py), [EngineConvert.py](../src/convert/engine/EngineConvert.py)                                                                 |
| Discovery, replay and selection               | [RegistryDiscover.py](../src/convert/adapters/registry/RegistryDiscover.py), [RegistryReadApi.py](../src/convert/adapters/registry/RegistryReadApi.py), [RegistrySelect.py](../src/convert/adapters/registry/RegistrySelect.py)   |
| SOLIDWORKS                                    | [Adapter.py](../src/convert/adapters/solidworks/core/Adapter.py), [Native.py](../src/convert/adapters/solidworks/core/Native.py), [Archive.py](../src/convert/adapters/solidworks/container/Archive.py)                           |
| Fusion reader and options                     | [Adapter.py](../src/convert/adapters/Fusion/Adapter.py), [ReaderOptions.py](../src/convert/adapters/Fusion/ReaderOptions.py), [DocumentRead.py](../src/convert/formats/Fusion/DocumentRead.py), [feature index](Fusion/README.md) |
| Fusion source proof                           | [InspectSource.py](../src/convert/formats/Fusion/SourceProof/InspectSource.py), [ProofLedger.py](../src/convert/formats/Fusion/SourceProof/ProofLedger.py)                                                                        |
| FreeCAD                                       | [Adapter.py](../src/convert/adapters/freecad/Adapter.py), [Native.py](../src/convert/adapters/freecad/Native.py), [Archive.py](../src/convert/adapters/freecad/Archive.py)                                                        |
| CATIA                                         | [Adapter.py](../src/convert/adapters/catia/Adapter.py), [Container.py](../src/convert/adapters/catia/Container.py), [Assembly.py](../src/convert/adapters/catia/Assembly.py)                                                      |
| Kit JSON                                      | [Reader.py](../src/convert/adapters/json/Reader.py)                                                                                                                                                                               |
| Neutral model and validation                  | [DocumentModel.py](../src/interchange/document/models/DocumentModel.py), [DocumentValidate.py](../src/interchange/document/validation/DocumentValidate.py)                                                                        |
| Geometry facts                                | [Parasolid.py](../src/convert/geometry/Parasolid.py), [Opencascade.py](../src/convert/geometry/Opencascade.py)                                                                                                                    |
| Existing research machinery                   | [methodology](Methodology.md), [oracle harness](tooling/harness), [trace tools](tooling/windbg), [Ghidra tools](tooling/ghidra), [ProgramDecomposition](tooling/ProgramDecomposition)                                             |
| Proposed stages, escalation, gates and F1–F12 | [AutomationPlan.md](AutomationPlan.md)                                                                                                                                                                                            |

The diagram intentionally excludes model names, pricing and API-specific request
settings: they do not define the deterministic system's architecture.
