# Proposed bound thin extrusion stage

This replaces the optional legacy extrusion-field proposal for future implementation. The [historical proposal](../ProductionContract.md), research closure and seven-file grammar delivery remain byte-exact. No production path is claimed or edited by this proposal. Root owns shared dispatch allocation and acceptance.

## Dedicated definition

Add `ThinExtrude(FeatureDef)` in `src/interchange/Features/FeatureThinExt.py`, with exactly these fields:

| Field                   | Contract                                                                         |
| ----------------------- | -------------------------------------------------------------------------------- |
| `DepthParameterId`      | actual owned live D1                                                             |
| `FirstWallParameterId`  | actual owned live D5                                                             |
| `SecondWallParameterId` | actual owned live D6, retained even when zero or absent from display enumeration |
| `ProfileEntityId`       | the actual sole open line in `FeatureStep.sketch_id`                             |
| `WallMode`              | exact integer 0, 1 or 2; Boolean values refuse                                   |
| `AxialReversed`         | exact Boolean from the independent end-condition reverse flag                    |

The three parameter IDs must be distinct and nonempty. The profile entity must be nonempty and resolve through the selected sketch. Do not inherit `ExtrudeFeature`, `DistanceExtrude`, shell semantics or a mixin carrying ordinary extrusion defaults. Do not add a field to `ExtrudeFeature`; ordinary serialized records must remain unchanged.

Register the new concrete type explicitly in `src/interchange/__init__.py`. No historical wire alias is needed: the new tag is `ThinExtrude`. Add a focused validator through `DocumentDefValidate.py`. Existing ordinary-feature gates use concrete definition checks, so the dedicated definition must fail them. SOLIDWORKS support selection rejects unsupported scope; FreeCAD target support alone is not feature admission, and its `CheckFeatures` gate must reject the missing thin feature before output. Verify the actual refusal boundary, not just a generic `supports` Boolean; do not generate writer output in this stage.

## Role evidence and preserved activity gap

The matching loader uses an internal dimension-state domain: `setDriving` writes `f68=0`, while `setDriven` writes `f68=1`. `getDriveState` reads that 16-bit member. All 40 files retain zero for D1, D5 and D6. The independently collected public API reports D1/D5 state 2, which is its distinct driving enum value. The same concrete dimension class and named loader setters establish D6's internal driving role even though D6 was not enumerated in the native API report.

Use existing `ParameterRole.KDriving` for source-proven internal `f68=0`; reject other internal codes in this bounded source path. Do not edit `EnumValues.py`, generic role consumers or existing role defaults. D6's live numeric value and role do not prove wall-mode activity or independent edit eligibility. Keep those claims explicitly unqualified.

A preliminary comparison incorrectly equated internal zero with the public API's unknown enum zero. That hypothesis is refuted by the exact matching setter constants. [Role evidence](Evidence/RoleMeaning.json) records the correction, accessor/setter RVAs and source/native domains separately. Do not claim a load/fixup phase changed the field; that mechanism was not established and is unnecessary to explain the different enum values.

Both thickness controls remain explicit public parameters with their original values, identities, source spans and separate display-cache evidence. Eight D6 live/API values differ from their zero display cache. Preserve varying cap thickness when cap ends are off. Do not infer activity, normalize an inactive control or replace it with a static scalar.

## Neutral model and validation paths

Only these existing shared interchange files need changes:

| Shared production path                                       | Proposed change                                                            |
| ------------------------------------------------------------ | -------------------------------------------------------------------------- |
| `src/interchange/__init__.py`                                | one direct definition import and explicit type registration                |
| `src/interchange/document/Validation/DocumentDefValidate.py` | dispatch dedicated thin validation, preserving ordinary extrusion branches |

Add focused new modules:

- `src/interchange/Features/FeatureThinExt.py`: dedicated six-field `ThinExtrude` record
- `src/interchange/Features/ThinParams.py`: positive owned driving D1/D5 and nonnegative owned driving D6, using existing finite unit-aware `GetDistParam` without weakening its callers
- `src/interchange/Features/ThinValues.py`: validate create-extrusion kind, actual selected open line and support frame; evaluate signed axial and single-wall intervals without using D6
- `src/interchange/document/Validation/ThinDefErrors.py`: report invalid thin references and controls at the document boundary

D6 remains linked and numerically validated. Geometry receives its identity and provenance through the definition but computes the supported wall intervals from D5 alone. Ordinary schemas and JSON fields remain unchanged. No new role enum or unknown-role gate is necessary for the observed internal state.

[The consumer audit](RoleConsumers.md) retains the investigated generic role fallthrough and evaluation paths. It is not a request to modify them. The new projector constructs explicit neutral parameters only after source proof, avoiding an unresolved native role being silently converted by the legacy non-display default.

## Source and public projection paths

Prefer one existing document-refinement hook over extending the large native records. This avoids any `Core/Native.py` change.

Root's only proposed shared SOLIDWORKS edit is one direct import and one call in `Core/Adapter.py::ProjectPartDoc`, into new `Core/Thin/ProjectThinDoc.py`. Pass the current document, archive, actual selected configuration and include-brep setting. Source proof must complete before replacement. Ordinary files return unchanged without extra metadata or schema changes.

Proposed new files under `src/convert/adapters/solidworks/Core/Thin/`:

| File                | Responsibility                                                                                              |
| ------------------- | ----------------------------------------------------------------------------------------------------------- |
| `ThinSource.py`     | immutable source contract retaining actual operation/profile roots, controls, frame and unclassified fields |
| `ReadThinSource.py` | full inherited graph closure and exact one-terminal-thin/create/single-profile/end domain                   |
| `WallOwner.py`      | actual display, handle, dimension and parameter ownership with separate live/cache values                   |
| `ReadWallOwner.py`  | nonlocal/shared/override/class/identity/finite-value refusals; D5 positive and D6 nonnegative               |
| `ThinLine.py`       | actual line/point/rule identities and Origin source ownership                                               |
| `ReadThinLine.py`   | exact open-profile proof from the saved nodes and selectors                                                 |
| `ThinSketch.py`     | faithful public line, Origin proxy and exactly three saved constraints                                      |
| `ThinParams.py`     | explicit four public parameters: profile length plus D1/D5/D6, with actual identities and spans             |
| `ThinBody.py`       | source atom/kernel/body identity and provenance proof record                                                |
| `ReadThinBody.py`   | exact configured/output atom and complete partition/face ownership checks                                   |
| `ThinGeometry.py`   | generative wall prism from neutral bindings and actual frame; exact directed-face/moment comparison         |
| `ProjectThinDoc.py` | atomic public document refinement after all source/semantic/body guards pass                                |

Keep the seven accepted grammar files frozen. Reuse `ReadNativeLink`, `IndexFeatures`, `ReadParents`, positive `ReadDepthOwner`, `ReadOriginComp`, `ReadOriginPoint`, `ReadPrismFrame`, existing body-atom and partition validators, `BuildPrism`, mass integration and directed-ring comparison. Do not relax ordinary extrusion, rectangle, closed-line or saved-blind-body whitelists. Production code must not import research code or native truth.

The existing annular Origin projection already represents a fully resolved external Origin proxy as a fixed construction point with the real component/Origin ownership. Reuse its ownership proof and projection policy for the selected actual proxy; do not invent a fixed constraint or replace the saved coincidence.

### Exact profile and dependencies

Require one line, two local endpoints and one external Origin proxy. Bind line handles through the complete raw roster, then obtain actual native identities. Require the current part's actual component alias, matching ghost, actual Origin root/point, equal source point positions and actual support/datum aliases.

Project exactly:

1. the saved horizontal type-4 or vertical type-5 line relation
2. the saved distance type-1 relation on actual start/end operands, referencing the actual profile-length parameter
3. the saved coincidence type-9 relation between the actual first endpoint and actual Origin proxy

The four basis-yz files carry vertical/local +y geometry; retain it. Do not generate a closed rectangle, close the line, fabricate four H/V constraints or infer API solver state from raw sketch words. Preserve source line flag 68 and the measured sketch-state domain only in this dedicated path. The public sketch remains open and the thin feature explicitly names its line.

Feature dependencies must name the actual profile and the profile's actual datum/Origin ancestry. D1/D5/D6 belong to the thin step; profile length belongs to the profile step. Retain existing stable public parameter IDs when they already resolve uniquely to the actual owners; refuse duplicate/ambiguous name identities rather than adding occurrence guesses.

### Body and geometry

Before assigning `design_body_id`, prove the selected configured atom is the thin feature's actual output. Require matching atom producer and modifier IDs, exact `ATOM_ID_2001`, `LAST_BODY_MODIFYING_FEATURE_ID` and `BODY_MATCH`, complete history/graph/attribute validation and the entire source face roster. Do not use an absent-match waiver or infer ownership from body order, mass or bounds.

Construct the wall rectangle from actual directed line endpoints and the live first wall width. Along the unit local perpendicular, mode 0 uses `[-D5, 0]`, mode 1 uses `[0, D5]`, and mode 2 uses `[-D5/2, D5/2]`. Axial bounds use independent live D1 and `AxialReversed`. Generate the complete prism with the existing builder; compare all six directed source rings and exact moments before binding it to the semantic body.

Use the source kernel body identity to associate the validated neutral body and feature output. In include-brep=False mode, omit the requested output geometry and classify metrics as not requested. Retain source/semantic proof without calling unavailable output geometry a decoding failure.

### Refusal and qualification

Any selected thin source outside the supported domain must remain explicitly unresolved, with a specific diagnostic and native definition. It must not fall through as ordinary solid extrusion. Validate into local immutable records and apply one document replacement, so failure cannot leave a half-projected sketch or parameter/body subset.

Modes 3, cap ends, bends, nonempty optional rows, shared/nonlocal controls, arbitrary open curves, multiple lines, draft, nonblind ends, offset starts, multiple terminal operations and unknown ancillary domains remain unsupported. Preserve varying cap thickness while cap ends are off, and retain unclassified `f38`, `f40`, `f54` and sketch state words separately. No derived scalar or native mass cache substitutes for any control.

Set explicit research qualification to false. The saved raw drive-state word, native API role observations and activity qualification must remain separate. D6 editability, held-out generalization, complete conversion and native load/rebuild/edit acceptance remain unfinished.

## Integration plan

Proposed normal-suite additions are `tests/Interchange/Document/ThinModelTests.py` and `tests/Convert/Geometry/ThinExtrudeTests.py`. The original private40 source integration remains an explicit process under this new research stage until corpus availability and normal-suite registration are resolved. No optional private-data test or separate CI lane is proposed.

First verify the dedicated record, source-proven roles and parameter guards at complete document serialization/validation and geometry component boundaries. Use independently authored neutral thin models for ordinary CI integration; no native output is produced. Check malformed, aliased or misowned controls refuse document validation and that the dedicated definition refuses ordinary writer admission. Preserve exact role and parameter JSON roundtrips. Verify existing ordinary extrusion JSON fingerprints remain unchanged.

Then run all 40 original native archives through the public SDK with the actual new definition, exactly three saved constraints, all four parameter owners, actual source body binding and include-brep true/false. Compare geometry to the sealed independent native report, repeat decoding, preserve native/source hashes before and after, and add real source-owner/selector/contradiction controls without modifying or publishing private native bytes. Run legacy rectangle, revolve, line, extent, reversal and source-owner compatibility through the existing suite.

Remote availability and suite registration for the private 40 files remain unresolved. No new lane, optional bypass, private fixture publication or secret forwarding is proposed. All native oracle jobs remain root-owned. This proposal authorizes no source edit, native job, writer output, commit or PR.
