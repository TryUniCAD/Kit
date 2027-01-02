# Supported formats and conversion evidence

## Scope and revision

This matrix records production source at `207bb542e8fe79c9f66c5ed56ad8907f68bf7a31`, inspected on 2026-12-30.
The [registration check](../../Changes/Commands/Discovery/FormatInventory.md#evidence-and-limits) separately verified the public registry and installed CLI at `21704e4adbf5da29a439df837a9ecaa7e594309f`.
The matrix describes existing contracts.
The [backlog](../../Maintenance/ConversionBacklog.md) owns implementation tasks and dependencies.
The [roadmap](../../../Roadmap.md) owns milestone order.

Read and write registration is separate from acceptance of a particular document.
Every native output claim must meet all [CAD success criteria](CadSuccessCriteria.md).
A successful decode, retained source archive, or capability flag does not establish editable conversion.

## Reused planning records

| Existing record                                                         | What it supplies                                                             | What remains separate                                                                            |
| ----------------------------------------------------------------------- | ---------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------ |
| [SOLIDWORKS planner catalogue](../Research/SolidworksPlannerCatalog.md) | Feature families, subfeatures, dependencies, research axes and explicit gaps | Its qualification fields remain unverified; catalogue presence does not mean implemented support |
| [Fusion planner catalogue](../Research/FusionPlannerCatalog.md)         | Build-bound API declarations, native schemas and capture provenance          | Declaration availability and codec coverage do not qualify conversion                            |
| [Automation register](../Research/AutomationSteps.md)                   | Research ownership and revision-bound evidence                               | Completed jobs do not establish accepted conversion directions                                   |
| [SOLIDWORKS corpus coverage](../../../re/solidworks/CorpusCoverage.md)  | Committed input coverage and reader/writer research boundaries               | Samples alone do not prove general feature support                                               |
| [Adapter discovery](../../../src/convert/api/ApiAvailable.py)           | Installed reader/writer metadata                                             | Metadata versions are not a complete vendor compatibility range                                  |

Reuse these records when extending this matrix.
Do not copy their full inventories or create another scheduling database.

## Registered readers and writers

The primary identifier selects the adapter. Each alias applies only to its listed direction.
A dash means no registration in that column.
An extension helps select a file format. Use an identifier or alias for a focused lookup.

| Family     | Primary identifier  | Reader aliases      | Read extensions           | Writer aliases | Write extensions          |
| ---------- | ------------------- | ------------------- | ------------------------- | -------------- | ------------------------- |
| SOLIDWORKS | `solidworks.sldprt` | `solidworks.sldasm` | `.sldprt`, `.sldasm`      | —              | `.sldprt`                 |
| Fusion     | `fusion.f3d`        | `f3d`               | `.f3d`                    | `f3d`          | `.f3d`                    |
| FreeCAD    | `freecad.fcstd`     | —                   | `.FCStd`                  | —              | `.FCStd`                  |
| CATIA V5   | `catia.v5`          | —                   | `.catpart`, `.catproduct` | —              | `.catpart`, `.catproduct` |
| NX         | —                   | —                   | —                         | —              | —                         |
| Creo       | —                   | —                   | —                         | —              | —                         |
| Rhino      | —                   | —                   | —                         | —              | —                         |
| AutoCAD    | —                   | —                   | —                         | —              | —                         |
| Kit JSON   | `interchange.json`  | —                   | `.json`                   | —              | `.json`                   |

The [offline compatibility check](../../Changes/Commands/Discovery/FormatInventory.md) compares these registrations with the public registry and installed CLI.
The check also guards the directional route matrix below. It cannot qualify a document or vendor version.

## Vendor versions and file types

Use the input and output columns independently.
**Bounded** means that only the linked profile has evidence.
**Unverified** means the adapter exists but Kit makes no compatibility promise for that application release.
**Unsupported** means Kit has no production path for that direction.
The version column fixes the first qualification target for each file type. Check the evidence before using a target.

| Family     | File type                              | Version to qualify                                     | Current input                                                                      | Current output                                                                  |
| ---------- | -------------------------------------- | ------------------------------------------------------ | ---------------------------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| SOLIDWORKS | Part `.SLDPRT`                         | 2026 SP04.1 (`34.4.1.1011`) and SP05.2 (`34.5.2.0604`) | Bounded for exact regenerated parts. Other vendor saves are unverified by release. | Bounded for the measured boss profile with a matching receipt from either build |
| SOLIDWORKS | Assembly `.SLDASM`                     | 2026 SP04.1 and SP05.2                                 | Unverified by release. Assembly inspection is available.                           | Unsupported                                                                     |
| Fusion     | Design `.f3d`                          | `2706.1.17`                                            | Bounded for strict reconstruction of the six constructor profiles                  | Bounded for the six measured profiles                                           |
| FreeCAD    | Document `.FCStd`                      | `1.1.4`                                                | Unverified                                                                         | Unverified. The three rectangle controls required research emission.            |
| CATIA V5   | Part `.CATPart`, product `.CATProduct` | V5-6 R2023                                             | Unverified                                                                         | Unverified                                                                      |
| NX         | Part or assembly `.prt`                | NX 2306                                                | Unsupported                                                                        | Unsupported                                                                     |
| Creo       | Part `.prt`, assembly `.asm`           | Creo Parametric 12                                     | Unsupported                                                                        | Unsupported                                                                     |
| Rhino      | Model `.3dm`                           | Rhino 8, version 8 files                               | Unsupported                                                                        | Unsupported                                                                     |
| AutoCAD    | Drawing `.dwg`                         | AutoCAD 2018, DWG `AC1032`                             | Unsupported                                                                        | Unsupported                                                                     |
| Kit JSON   | Neutral document `.json`               | `CadDocument` schema `1.0` at the pinned revision      | Supported for valid interchange documents                                          | Supported for neutral serialization                                             |

Treat unlisted releases, service packs and intermediate builds as unverified for registered directions.
Unsupported directions remain unavailable on every version.
For an unknown source version, record the producer and build before claiming compatibility.
A successful probe or read cannot supply missing version evidence.
These limits guide selection. The SDK does not enforce a general vendor-version filter.

The [SOLIDWORKS receipt check](../../../src/convert/adapters/solidworks/Core/Writing/Measured/ReadPartMeas.py) matches the executable digest, product and build.
These identify the measuring application. They do not identify the author of an arbitrary input.
The [Fusion report](../../../re/Fusion/LocalOracle/PublicAdapter/NativeAcceptance.json) identifies the application that tested the six outputs.
The [FreeCAD witness](../../Changes/Freecad/FreeCadInitialOpenWitness.md) records strict refusal and separate research measurements.
The [document model](../../../src/interchange/document/Models/DocumentModel.py) supplies the JSON schema default. The codec at this revision defines the contract.

For families without a measured release, the selected versions define test inputs for B09 and B12.
The [CATIA and NX formats](https://help.solidworks.com/2024/English/SolidWorks/Sldworks/c_sw_3d_interconnect.htm), [Creo file types](https://support.ptc.com/help/creo/creo_pma/r12/usascii/fundamentals/fundamentals/About_File_Types.html), [Rhino save options](https://docs.mcneel.com/rhino/8/help/en-us/fileio/rhino_3dm_import_export.htm) and [DWG codes](https://www.autodesk.com/support/technical/article/caas/sfdcarticles/sfdcarticles/drawing-version-codes-for-autocad.html) identify formats only.
NX and Creo both use `.prt`. Record the originating application and preserve any Creo save number separately from the product release.
Standalone conversion remains unavailable for `.SLDDRW`, `.f3z`, `.f2d`, `.CATDrawing`, `.drw` and `.dxf`.
The separate [SOLIDWORKS drawing inventory](../../Changes/Solidworks/Inspection/Drawings/SolidworksSheetInventory.md) inspects saved sheet and view metadata in a bounded 2026 profile.
Each [saved sheet](../../Changes/Solidworks/Inspection/Drawings/SolidworksSheetProperties.md) includes its name index and paper text, with property-view and template text when present.
[Drawing references](../../Changes/Solidworks/Inspection/Drawings/SolidworksDrawingReferences.md) additionally check saved external part paths and expose sheet format references. Both paths are read-only and open no referenced files.
An [embedded drawing](../../Changes/Fusion/FusionDrawingPersistenceModel.md) supplies no standalone DWG evidence.

## File types, versions and feature boundaries

| Family     | Version evidence                                                                          | Read boundary                                                                                                        | Write boundary and remaining gaps                                                                                                                                                                                                                                                                                                                                                                                               |
| ---------- | ----------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| SOLIDWORKS | Exact measured part builds `34.4.1.1011` and `34.5.2.0604`; broader read range unverified | Part/assembly interpretation with retained native state; opaque native definitions remain outside portable semantics | Bounded Front-plane loop of 3–64 straight segments and one blind boss, with exact offline receipt; sketch constraints/dimensions outside that profile refuse. Assembly writing unsupported. [Part contract](../../Changes/Solidworks/Construction/SolidworksMeasuredPartPublication.md), [build extension](../../Changes/Solidworks/Construction/SolidworksEncoderOracleBuild.md), [reader](../Adapters/Solidworks.md)          |
| Fusion     | Native acceptance recorded on `2706.1.17`; broader version range unverified               | Strict qualified constructor, circular and rectangle graph contracts; partial inspection is a separate reader mode   | Parameter, circle, rectangle, cylinder, cuboid and frustum constructor profiles; exact native-state reconstruction under projection agreement. Arbitrary graphs, ordinary edited saves and general cross-format histories remain unqualified. [Public contract and measurements](../../Changes/Fusion/Adapter/FusionPublicAdapter.md)                                                                                           |
| FreeCAD    | Scoped witnesses on `1.1.4`; metadata `1.0` is not an audited vendor-version range        | Archive/object graph, implemented sketches, expressions, features and assembly mappings                              | Implemented native emission and retained routes have different contracts. Fresh extrusion attestation remains false in the scoped audited path; strict publication refuses it. Other families require independent qualification. [Adapter](../Adapters/Freecad.md), [initial-open witness](../../Changes/Freecad/FreeCadInitialOpenWitness.md), [attestation limit](../../Changes/Freecad/FreeCadInitialGeometryAttestation.md) |
| CATIA V5   | V5/`V5_CFV2` container; release/service-pack range unverified                             | Bounded native interpretation and embedded neutral manifest recovery                                                 | Source reconstruction and generated neutral carriers do not establish editable native feature reconstruction. Full geometry/history and measured target acceptance remain open. [Adapter](../Adapters/Catia.md), [metadata](../../../src/convert/adapters/catia/Format.py)                                                                                                                                                      |
| NX         | No qualified release                                                                      | Unsupported                                                                                                          | B09 needs part history and assembly occurrence controls. PR #115 closed without merge.                                                                                                                                                                                                                                                                                                                                          |
| Creo       | No qualified release                                                                      | Unsupported                                                                                                          | B09 needs feature, relation and component reference controls. Historical PSB PR #117 closed without merge.                                                                                                                                                                                                                                                                                                                      |
| Rhino      | No qualified release                                                                      | Unsupported                                                                                                          | B09 needs geometry, units, layers, materials and applicable history controls.                                                                                                                                                                                                                                                                                                                                                   |
| AutoCAD    | No qualified release                                                                      | Unsupported                                                                                                          | B09 needs standalone drawing controls with layouts, blocks, dimensions and references.                                                                                                                                                                                                                                                                                                                                          |
| Kit JSON   | Current neutral model/codec at the pinned revision; no CAD vendor version applies         | Typed `CadDocument` JSON; developer decode reports are a different envelope                                          | Neutral serialization, not native CAD acceptance. Retained native state remains subject to each destination's admission checks. [JSON contract](../Adapters/Json.md)                                                                                                                                                                                                                                                            |

The [production adapter directory](https://github.com/TryUniCAD/Kit/tree/207bb542e8fe79c9f66c5ed56ad8907f68bf7a31/src/convert/adapters) establishes the absent families at this revision.
For CATIA V5, both document types still need independent release-specific controls for native history and component links.
For each missing control, retain an independent source and a held-out case before extending a claim.

## Bounded circular offset reader extension

The [offset-start reader](../../Changes/Fusion/Readers/FusionOffsetStartReader.md) adds strict SDK and CLI inspection of an identity-XY unconstrained circle followed by an untapered NewBody extrusion with positive two-sided distances and a signed OffsetStart parameter.
It preserves five distinct owned parameter roles and requires the existing current-body, journal, snapshot, geometry and mass proofs.
The initial 139-file replay admits 109 XY files and explicitly refuses 30 XZ/YZ files.
The returned graph remains read-only; this extension changes the source read boundary without expanding the write or directional conversion matrix below.

## Directional route matrix

Rows are sources and columns are destinations.
Use the [version and file type limits](#vendor-versions-and-file-types) at both endpoints before reading a cell.
An unsupported input or output rules out the route. An unverified endpoint cannot yield a verified version pair.
For example, the SOLIDWORKS diagonal permits no assembly output or inferred conversion between service packs.

- **B**: bounded reconstruction documented in the linked contract; not a blanket conversion claim.
- **S**: supported neutral serialization contract; not vendor acceptance.
- **U**: unverified complete editable route; registration or a bounded subcase may exist.
- **X**: unsupported in this production revision because an endpoint has no adapter.

| Source → destination | SOLIDWORKS | Fusion | FreeCAD | CATIA V5 | NX  | Creo | Rhino | AutoCAD | Kit JSON |
| -------------------- | ---------- | ------ | ------- | -------- | --- | ---- | ----- | ------- | -------- |
| SOLIDWORKS           | B          | U      | U       | U        | X   | X    | X     | X       | U        |
| Fusion               | U          | B      | U       | U        | X   | X    | X     | X       | U        |
| FreeCAD              | U          | U      | U       | U        | X   | X    | X     | X       | U        |
| CATIA V5             | U          | U      | U       | U        | X   | X    | X     | X       | U        |
| NX                   | X          | X      | X       | X        | X   | X    | X     | X       | X        |
| Creo                 | X          | X      | X       | X        | X   | X    | X     | X       | X        |
| Rhino                | X          | X      | X       | X        | X   | X    | X     | X       | X        |
| AutoCAD              | X          | X      | X       | X        | X   | X    | X     | X       | X        |
| Kit JSON             | U          | U      | U       | U        | X   | X    | X     | X       | S        |

SOLIDWORKS **B** covers only the receipt-bound part profile above; `.SLDASM` output remains unsupported.
The [measured SDK round trip](../../Changes/Solidworks/Construction/MeasuredPartSdk.md) is limited to those exact generated parts.
The general SOLIDWORKS and Kit JSON routes remain unverified.
The [measured CLI JSON route](../../Changes/Commands/Parts/SolidworksMeasuredJson.md) is limited to exact, reproducible Kit-generated parts within that profile. Both general JSON directions retain **U** pending independent qualification.
Fusion **B** covers the public contract's reconstructed graphs, not all `.f3d` documents.
The [independent circular draft reader](../../Changes/Fusion/Readers/FusionIndependentDraftReader.md)
adds read-only XY two-sided source inspection with separate taper controls and complete live/snapshot validation.
The [qualified XZ extension](../../Changes/Fusion/Readers/FusionDraftFrameReader.md)
adds source-owned principal XZ placement, preserving the world solid and separate local sketch sheet.
Its SDK and CLI write paths remain refused; native conversion acceptance is not added.
The [constant top-rim fillet reader](../../Changes/Fusion/Readers/FusionCircularRimReader.md) adds read-only inspection of the measured three-feature circular family, with explicit selected-edge and bound radius/weight roles. It validates the predecessor snapshot and complete final analytic solid; native output remains unqualified.
Both bounded contracts include neutral JSON transport of admitted state.
This does not qualify arbitrary JSON-to-native graphs or complete native-to-neutral semantics.
A **U** cell does not assert every input fails or that no writer exists.
It withholds complete route acceptance until source fidelity, target edits and held-out evidence are established together.

B02–B05 own the first SOLIDWORKS ↔ Fusion qualification.
B12 owns complete directional acceptance, including feature, version and application evidence for each promised route.
The [automation register](../Research/AutomationSteps.md#deterministic-encoder-work) records bounded encoder results and remaining whole-source admission.
B06/B07 own broader feature histories, assemblies, configurations and drawings.
B09 owns the missing production families.
The [B01 owner](../../Maintenance/ConversionBacklog.md#b01-version-and-file-type-baseline) maintains all 81 decisions.
The [SDK scopes](../../Planning/SdkScopes.json) track each read, write and ordered pair separately.
B12 must record the exact source and target versions, file types, controls, held-out results and tested revision for each accepted direction.
Reversing the direction requires separate evidence.

## Open work and coordination

On 2026-12-30, [#368](https://github.com/TryUniCAD/Kit/pull/368), [#366](https://github.com/TryUniCAD/Kit/pull/366), [#299](https://github.com/TryUniCAD/Kit/pull/299) and [#335](https://github.com/TryUniCAD/Kit/pull/335) had merged into their respective bases.
The [SOLIDWORKS writer work](https://github.com/TryUniCAD/Kit/pull/121) remains separate from the measured Kit JSON route.
The [Fusion reader deliveries](../../Maintenance/ConversionBacklog.md#fusion-reader-delivery) merged through [#515](https://github.com/TryUniCAD/Kit/pull/515). Their tracking, top-face offset, blind-hole and mirror checks cover offline reading only.

Historical [PR #115](https://github.com/TryUniCAD/Kit/pull/115), [PR #116](https://github.com/TryUniCAD/Kit/pull/116) and [PR #117](https://github.com/TryUniCAD/Kit/pull/117) are closed without merge.
They are not active production adapter deliveries.
Refresh replacement ownership before starting new format work.

## Maintain the matrix

1. Pin the inspected production revision and the exact acceptance evidence.
2. Read installed metadata and the corresponding adapter contract.
3. Link feature/version details to the existing catalogue or owning register.
4. Record read, write and directional acceptance separately.
5. Preserve unsupported and unverified cells when evidence is missing.
6. Refresh linked PR state before claiming work.
7. Update the backlog owner, delivery and exit evidence with each scoped change.

The original audit used source inspection and remote PR metadata only.
The offline registration check leaves native acceptance and conversion policy unchanged.
