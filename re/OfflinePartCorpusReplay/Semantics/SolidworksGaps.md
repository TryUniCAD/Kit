# SOLIDWORKS semantic gaps in the existing offline replay

The replay decoded 57 files. It added no recovered rules or native qualification.
All input hashes and every unresolved JSON pointer are retained in `SolidworksGaps.json`.
The observations below describe the existing decoder output at `092fd3152f41aeaf806a19f6470edc0dbfcee6b2`.

## What the counts mean

The 21,244 findings are overlapping observations, not unknown feature families or unique opaque bytes.
The 2,449 native-only timeline definitions split as follows.

| Occurrence category | Count |
| --- | ---: |
| document_context_and_folders | 919 |
| sketch_timeline_reference | 743 |
| reference_geometry | 281 |
| user_operation | 225 |
| lighting_presentation | 222 |
| system_origin | 57 |
| sheet_metal_context | 2 |

The 743 sketch rows already bind 743 neutral sketches. The 57 Origin rows are separate system records.
The 225 user-operation rows span 15 observed labels; this does not establish 15 unsupported families.
Folders, equations/material containers, datums and lights retain real semantics; their classification does not waive preservation.

## Unresolved observation groups

| Reason | Count |
| --- | ---: |
| `retained_bytes_are_not_portable_semantics` | 12010 |
| `native_only_record` | 6458 |
| `uninterpreted_native_code` | 2175 |
| `direction_frame_operation_require_independent_evidence` | 431 |
| `reader_diagnostic` | 109 |
| `independent_source_inventory_and_native_acceptance_unavailable` | 57 |
| `unresolved_inch_dimension` | 4 |

Native-only records comprise 2,449 timeline definitions and 4,009 sketch geometry records.

| Native geometry hint | Count |
| --- | ---: |
| reference | 1672 |
| circle | 837 |
| line | 643 |
| native | 405 |
| spline | 351 |
| ellipse | 58 |
| arc | 43 |

These geometry hints do not establish decoded geometry or a complete option domain.

## Concrete next investigations

1. **Sketch ownership and references.** The 2,018 native operand-code observations belong to 1,185 constraints. Of those constraints, 414 have empty public references (621 observations). Another 771 have public references that resolve to sketch entity IDs (1,397 observations) while preserving native-code evidence. Audit those two cases separately. Entity-ID resolution alone does not prove dimensional meaning.
2. **Native operation definitions.** Inspect the 225 native-only user-operation rows using existing controlled family findings. Preserve the broader document, datum, sketch and presentation records separately.
3. **Termination evidence.** There are 109 affected timeline attribute fields and 48 definition fields. Of the 157 observations, 129 say `native:None`; these represent a missing parsed termination code, not a recovered enum. The remaining 28 retain numeric codes. Trace existing parser and projection paths before proposing a code mapping.
4. **Inch dimensions and legacy properties.** Four inch dimensions lack unique source binding. Retain ambiguity. Separately inspect the 52 unresolved native-name diagnostics; the 57 property diagnostics explicitly concern unsupported legacy property layouts.
5. **Qualification and retention.** Keep 431 direction/frame/operation requirements, 57 generic inventory/native-qualification markers and 12,010 retained-byte observations separate. Do not remove broad evidence requirements solely because another representation looks structurally valid.

## Work that can proceed offline

- Inspect immutable source spans, ownership graphs, existing loader findings and already captured discovery manifests.
- Compare existing independently measured discovery controls with current portable projections.
- Review PR #459 changes and coordinate its owned adapter, sketch and comparator files before proposing another repair.
- Extend a neutral representation or decoder only from corroborated existing knowledge. Validate against untouched held-out files without fitting their values.
- Recompute receipt integrity and structural graphs. These checks do not replace source inventories or target measurements.

## Work that needs controlled CAD evidence

First check whether existing pinned captures already contain the exact required measurement. New captures are required only for missing evidence.

- Endpoint, reference, support-plane or constraint ownership not established by existing API inventories.
- Forward/reverse, plane/frame, merge/new-body/cut, selected-body, termination and second-side contrasts absent from discovery captures.
- Missing geometry types, feature options or version-specific property layouts.
- Independent load, rebuild, geometry measurement, driving edits, restore, save and fresh-process reopen for any new acceptance claim.

The selected 57 holdout files are validation inputs. They must not become training controls through copies or relabeling.

## Existing ownership and findings

[PR #459](https://github.com/TryUniCAD/Kit/pull/459), owned by Stephen316, is open at `a9783984e21c62b9bd07537570a479d4dfa9f6ee`.
It owns bounded native/API dialect comparison, sketch aliases/joins, support-plane direction, saved-layout and body-owner repairs.
This inventory did not rerun or independently verify its reported native measurements.
[PR #121](https://github.com/TryUniCAD/Kit/pull/121) retains separate generative/native construction research.
[PR #120](https://github.com/TryUniCAD/Kit/pull/120) retains its historical controlled decode-publication scope.
No owner or feature-family claim was transferred.

- `Documentation/Changes/Solidworks/Inspection/Model/SolidworksFeatureDefinitionEvidence.md`: Existing explanation of native-only folders, origins, principal datums and sketches; direction/frame/operation control requirements
- `Documentation/Reference/Research/SolidworksResearchReader.md`: Existing research reader, independent inventory boundary and discovery census of captured controls
- `Documentation/Changes/Research/Inference/DiscoveryControlEligibility.md`: Discovery eligibility; reserved holdout hashes remain excluded from inference even when supplied as controls
- `Documentation/Changes/Research/Inference/ScalarRecordRoles.md`: Driving/display/unclassified scalar roles and operand evidence; equality alone does not prove sketch ownership
- `Documentation/Changes/Solidworks/Inspection/Presentation/SolidworksSketchDimensionRecords.md`: Previously decoded P02/P04 controlled dimension records and remaining presentation fields
- `Documentation/Changes/Solidworks/Inspection/Parts/SolidworksBossDirectionOwner.md`: Bounded source-owned sketch direction identity; not a blanket direction proof
- `Documentation/Changes/Solidworks/Inspection/Parts/SolidworksOriginSupportOwner.md`: Bounded origin-to-datum ownership and separate sketch support
- `Documentation/Changes/Research/Readers/SolidWorksThroughAllProjection.md`: Bounded depthless through-all cut projection with retained termination evidence
- `Documentation/Changes/Research/SolidWorksResolvedInchLengths.md`: Existing unique owner/role/unit/display checks; unresolved inch dimensions must remain blocked
- `Documentation/Changes/Research/Readers/IndexedInchScalarBinding.md`: Owner-scoped scalar index preserves duplicate-name ambiguity
- `Documentation/Gotchas/Research/Readers/InchNamesRemainAmbiguous.md`: No first/last-candidate or value-filter workaround for ambiguous ownership
- `Documentation/Gotchas/Research/ReaderReplayIsNotPortableSemantics.md`: Retained bytes and JSON validity do not establish complete portable semantics
- `re/solidworks/features/Revolve.md`: Historical revolve field notes with explicit opaque end/axis branches; historical labels do not qualify unseen versions
- `re/Playbook/CorpusCorrelation.md`: Discovery versus held-out validation and need for loader and measured evidence

## Traceable examples

Each example below binds the original input SHA-256, neutral JSON pointer and receipt finding. Complete pointers are in the JSON ledger.

- **reason: retained_bytes_are_not_portable_semantics** — 12010 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/brep_payloads/$tuple/0/data`
- **reason: native_only_record** — 6458 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/feature_timeline/$tuple/0/definition`
- **reason: uninterpreted_native_code** — 2175 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/feature_timeline/$tuple/30/attributes/end_condition`
- **reason: direction_frame_operation_require_independent_evidence** — 431 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/feature_timeline/$tuple/26/definition`
- **reason: reader_diagnostic** — 109 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/diagnostics/$tuple/0`
- **reason: independent_source_inventory_and_native_acceptance_unavailable** — 57 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer ``
- **reason: unresolved_inch_dimension** — 4 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/Piston Ring KF.SLDPRT`, SHA-256 `9a8cf4bc4d41512785c2aa3f18eafcd8a51296683eaff75a6bd9f3c8dfe23128`, JSON pointer `/parameters/$tuple/0/value`
- **native_feature_kind: Sketch** — 800 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/feature_timeline/$tuple/16/definition`
- **native_feature_kind: Plane** — 267 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/feature_timeline/$tuple/13/definition`
- **native_feature_kind: Directional** — 165 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/feature_timeline/$tuple/42/definition`
- **native_feature_kind: Notes** — 114 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/feature_timeline/$tuple/7/definition`
- **native_feature_kind: Ambient** — 57 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/feature_timeline/$tuple/18/definition`
- **native_feature_kind: Annotations** — 57 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/feature_timeline/$tuple/6/definition`
- **native_feature_kind: Comments** — 57 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/feature_timeline/$tuple/0/definition`
- **native_feature_kind: Design Binder** — 57 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/feature_timeline/$tuple/5/definition`
- **native_feature_kind: Equations** — 57 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/feature_timeline/$tuple/11/definition`
- **native_feature_kind: Exploded Views** — 57 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/feature_timeline/$tuple/19/definition`
- **native_feature_kind: Favorites** — 57 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/feature_timeline/$tuple/1/definition`
- **native_feature_kind: History** — 57 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/feature_timeline/$tuple/2/definition`
- **native_feature_kind: Lights, Cameras and Scene** — 57 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/feature_timeline/$tuple/17/definition`
- **native_feature_kind: Markups** — 57 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/feature_timeline/$tuple/20/definition`
- **native_feature_kind: SOLIDWORKS Materials** — 57 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/feature_timeline/$tuple/12/definition`
- **native_feature_kind: Selection Sets** — 57 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/feature_timeline/$tuple/3/definition`
- **native_feature_kind: Sensors** — 57 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/feature_timeline/$tuple/4/definition`
- **native_feature_kind: Solid Bodies** — 57 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/feature_timeline/$tuple/10/definition`
- **native_feature_kind: Surface Bodies** — 57 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/feature_timeline/$tuple/9/definition`
- **native_feature_kind: Extrusion** — 38 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/feature_timeline/$tuple/28/definition`
- **native_feature_kind: HoleWizard** — 38 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/ARBOL DE LEVAS DE ADMISIÓN_DERECHO.SLDPRT`, SHA-256 `73f0b499c5829b5bfbdcdbb0700eee22e97c7ad6dc0a4d78c177c4d45ff5aa2c`, JSON pointer `/feature_timeline/$tuple/56/definition`
- **native_feature_kind: Mirror** — 36 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/CUBIERTA.SLDPRT`, SHA-256 `007bee3c796d22aeebcf3b48b6ca81b048b7a8bbe403d094aba34e98b2074138`, JSON pointer `/feature_timeline/$tuple/37/definition`
- **native_feature_kind: LPattern** — 23 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/ARBOL DE LEVAS DE ADMISIÓN_DERECHO.SLDPRT`, SHA-256 `73f0b499c5829b5bfbdcdbb0700eee22e97c7ad6dc0a4d78c177c4d45ff5aa2c`, JSON pointer `/feature_timeline/$tuple/29/definition`
- **native_feature_kind: CirPattern** — 16 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/CARRERA DE EMPUJE.SLDPRT`, SHA-256 `8a223fa7b6ef6e3a53f403f2d9aff4dd854fe01fbf9adc7580585491c10f4fbf`, JSON pointer `/feature_timeline/$tuple/43/definition`
- **native_feature_kind: Axis** — 14 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/CARRERA DE EMPUJE.SLDPRT`, SHA-256 `8a223fa7b6ef6e3a53f403f2d9aff4dd854fe01fbf9adc7580585491c10f4fbf`, JSON pointer `/feature_timeline/$tuple/42/definition`
- **native_feature_kind: Hole Thread** — 11 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/CUBIERTA.SLDPRT`, SHA-256 `007bee3c796d22aeebcf3b48b6ca81b048b7a8bbe403d094aba34e98b2074138`, JSON pointer `/feature_timeline/$tuple/119/definition`
- **native_feature_kind: Sweep** — 11 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/BANDA DE DISTRIBUCIÓN.SLDPRT`, SHA-256 `f958d53c32cb6eb76efac95a3568eb7f5e4e2cceba5db31afdc8f092f5c3718b`, JSON pointer `/feature_timeline/$tuple/26/definition`
- **native_feature_kind: Loft** — 10 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/MULTIPLE DE ADMISIÓN.SLDPRT`, SHA-256 `f80ac7122e2d4444d3540cd9290b49a1b80888414c7dfece7574f2f670e7d11c`, JSON pointer `/feature_timeline/$tuple/63/definition`
- **native_feature_kind: Cut-Sweep** — 9 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/feature_timeline/$tuple/39/definition`
- **native_feature_kind: VarFillet** — 9 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/CUBIERTA.SLDPRT`, SHA-256 `007bee3c796d22aeebcf3b48b6ca81b048b7a8bbe403d094aba34e98b2074138`, JSON pointer `/feature_timeline/$tuple/48/definition`
- **native_feature_kind: AdvancedHole** — 6 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/BLOQUE V8.SLDPRT`, SHA-256 `a4611e1bebd809d421c49e772de65e75513c013d57e4bc4379e36f65f49b5851`, JSON pointer `/feature_timeline/$tuple/107/definition`
- **native_feature_kind: Cut** — 6 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/Right Side Exhaust Tube.SLDPRT`, SHA-256 `a6f2ba8fbf300993c7843524d5453e2cd1e6c108bfae1c37effc7b4b47e3db15`, JSON pointer `/feature_timeline/$tuple/39/definition`
- **native_feature_kind: Cut-Loft** — 5 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/MULTIPLE DE ADMISIÓN.SLDPRT`, SHA-256 `f80ac7122e2d4444d3540cd9290b49a1b80888414c7dfece7574f2f670e7d11c`, JSON pointer `/feature_timeline/$tuple/64/definition`
- **native_feature_kind: Folder** — 4 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/feature_timeline/$tuple/22/definition`
- **native_feature_kind: Helix/Spiral** — 4 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/feature_timeline/$tuple/37/definition`
- **native_feature_kind: Body-Delete/Keep ** — 3 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/ARBOL DE LEVAS DE ADMISIÓN_IZQUIERDO.SLDPRT`, SHA-256 `23e006616ceee47c8bcf789c1dbf5e1fbff2fc9c2f7db168c4c1c4eec3b914a5`, JSON pointer `/feature_timeline/$tuple/47/definition`
- **native_feature_kind: Tables** — 3 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/feature_timeline/$tuple/21/definition`
- **native_feature_kind: Sheet-Metal Master** — 2 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/6MM x 12MM -  Steel 12-Point Screw.SLDPRT`, SHA-256 `fe262d3166486ad7c5611ab999900001e06ba57f7e8f7b0c1dd1ee9cf42ed5c6`, JSON pointer `/feature_timeline/$tuple/38/definition`
- **native_code_context: /sketches/$tuple/*/constraints/$tuple/*/attributes/native_references/$tuple/*** — 2018 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/ARBOL DE LEVAS DE ADMISIÓN_DERECHO.SLDPRT`, SHA-256 `73f0b499c5829b5bfbdcdbb0700eee22e97c7ad6dc0a4d78c177c4d45ff5aa2c`, JSON pointer `/sketches/$tuple/0/constraints/$tuple/4/attributes/native_references/$tuple/0`
- **native_code_context: /feature_timeline/$tuple/*/attributes/end_condition** — 109 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/feature_timeline/$tuple/30/attributes/end_condition`
- **native_code_context: /feature_timeline/$tuple/*/definition/end_condition** — 48 observations; `re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`, SHA-256 `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`, JSON pointer `/feature_timeline/$tuple/30/definition/end_condition`
