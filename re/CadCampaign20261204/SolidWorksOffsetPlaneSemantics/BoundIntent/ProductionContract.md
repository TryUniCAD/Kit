# Bound offset-plane semantic stage proposal

Status: exact contract and focused amendments approved by root; frozen Source4 implementation passed the original-input and compatibility gates and awaits root review/accepted-revision replay. Source5 is accepted at `6b34384f5fca73e571fd0381d47686fc9f9676fe`. The previous source-only `Production/` stage and its indexed files remain immutable.

## Evidence and bounded domain

The complete source5 graph closes all three original discovery A/E/B files. Actual selected `moRefPlane_c` roots own their `moFaceRefPlnData_c` through `f6f8`; the construction owns its parent through embedded `f90.f58` and its live offset through `f98.f850[0].o.ff0.f28`. The final scalar node is `moLengthParameter_c`, the actual distance dimension is `ParallelPlaneDistanceDim_c`, and its source internal driving code is zero. This is separate from the independent API driving enum value two. The actual component aliases the current configuration root; its persistent parent identity selects an indexed principal plane. Object-map indices, persistent identities and dimension ID 35 are different domains. None becomes a production constant.

Runtime selection must come from the complete native feature inventory and actual typed graph class, not an observed name, feature ID, numerical distance or the preceding timeline item. Read the actual parameter label only after following the owner chain, to preserve its existing public label and ID. Require unique labels/IDs in the proven owner; expressions, overrides, duplicate bindings and unowned references refuse. No `D1` or `offset_mm` literal selects a control.

Only the observed positive local single-parent distance branch is proposed. Require the exact source schema/version/context and the observed raw construction domain (`fa0=0`, `fa4=1`, `fb4=0`, `has_fa8=0`) plus the complete qualified wrapper/geometry/parameter fields recorded by `FrameEvidence.json`. Retain these raw values under source provenance; do not call `fa0` authored reversal or assign physical semantics to `fa4`. Distances must be finite and strictly positive. Principal parent class/schema, self-part alias, parent frame and source definition subtype must agree. Initially require the measured principal frame domain (origin zero, right-handed X/Y/+Z, `ReadDatumFrame` axis 3), identified geometrically and structurally rather than by principal-plane display name or persistent number. Other principal axes, constructed parents, remote parts, flips, angles, optional branches, zero and negative distances are explicitly unresolved. This admits an explained branch predicate, not a whitelist of case hashes or measured 15/18 values. Generalization remains unqualified until holdouts.

No native API report is a production dependency. The independent report verifies the interpretation in this research packet only. No `re/`, source corpus, native runtime, captured scalar table or vendor binary is imported by production.

## Dedicated definition and values

Add `OffsetPlane(FeatureDef)` with exactly three required string fields:

| Field               | Meaning                                       |
| ------------------- | --------------------------------------------- |
| `SupportPlaneId`    | Plane produced by this reference feature      |
| `ReferencePlaneId`  | Actual parent support-plane identity          |
| `OffsetParameterId` | Sole source-owned live driving length control |

Both plane IDs must be nonempty and distinct; the parameter ID must be nonempty. The definition does not inherit static `ReferencePlaneFeature`, `BoundDatum`, or any writer-supported feature. There is no captured zero frame, scalar snapshot, reversal flag or invented inactive second control. Ordinary feature schemas and JSON stay unchanged.

`GetOffsetFrame(Step, Definition, Parameters, Frames)` requires a nonsuppressed reference step, exactly its owned offset parameter, no sketch, no boolean operation or output body, and both actual support planes. The parameter must have the same owning feature, `ParameterRole.KDriving`, a typed finite length with supported units, no expression/dependency/override branch, and positive value. Reuse `GetDistParam` for unit and ownership checks and `GetExtFrame` for rigid-frame validation. Derive origin as `parent.origin + offset_mm * parent.z_axis`, preserving all three parent axes. The current produced support frame must agree in all twelve coordinates, and its `offset_parameter_id` must equal the bound control. This is an evaluation/validation contract: a caller editing the parameter must also rebuild the current produced frame through `GetOffsetFrame`; the stale pre-edit frame must fail document validation.

A separate document graph check validates a unique declared produced plane and exactly one earlier reference input. It rejects self/forward dependencies, cycles and chained new offset planes. If a parent has a declared static plane definition, its support ID must match. Ordinary native principal-plane fallback definitions have no declared plane-producer link; the neutral graph cannot recover that missing semantic declaration. Exact input root to principal support identity is therefore established at the source adapter boundary through the complete typed alias chain, NativeModel persistent plane identities/provenance and full source/public/native frame comparisons. This limitation is explicit; there is no native attribute or ID-prefix inference. All principal/legacy parent frames remain untouched. Do not silently rebind downstream sketches or bodies. For original A/E/B only the selected reference node/parameter/support link changes; all unrelated geometry stays byte-identical.

## Source frame reconciliation

`VerifyFrameEvidence.py` reads only already-whitelisted scalar/frame evidence and reuses actual `FrameXform`. All three originals pass complete source root/normal, inverse-transform structure/values, neutral twelve-coordinate and independent native twelve-coordinate comparisons. `FrameEvidence.json` binds input hashes and the exact existing `FrameXform.py` hash.

Source values and `PlaneFrame` remain in metres. Derive world source origin from actual parent plus the live source scalar; call existing `FrameXform` to derive the entire inverse world-to-plane transform and compare its complete key set, scale, matrix-presence flag, matrix entries if present and translations with `geometry.f20`. Also compare source root and normal. The observed `f20.f68=-0.015/-0.018/-0.015` m is an inverse translation, while the actual world origin is positive. Convert exactly once to millimetres for neutral support frames; never copy the inverse translation to a neutral world origin. Compare all axes against source/parent and native evidence. Position tolerances are 1e-12 m source, 1e-8 mm neutral/native; direction tolerance is 1e-10. No flags are inferred from frame signs.

## Exact production ownership requested

New paths:

| Path                                                                | Complete responsibility                                                               |
| ------------------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| `src/interchange/Features/FeatureOffsetPlane.py`                    | Three-field dedicated definition and identity guard                                   |
| `src/interchange/Features/OffsetPlaneValues.py`                     | Owned driving control evaluation and parent-derived world frame                       |
| `src/interchange/document/Validation/OffsetPlaneValidate.py`        | Definition, live binding and complete current-frame checks                            |
| `src/interchange/document/Validation/OffsetPlaneGraph.py`           | Whole-document producer uniqueness, dependency/order and bounded parent-domain checks |
| `src/convert/adapters/solidworks/Core/Planes/OffsetPlaneSource.py`  | Immutable proven owner graph/result, not a generic helper                             |
| `src/convert/adapters/solidworks/Core/Planes/ReadOffsetSource.py`   | Complete source-context graph, selected class inventory and root closure              |
| `src/convert/adapters/solidworks/Core/Planes/ReadOffsetOwner.py`    | Actual parent wrapper/component/config aliases and principal root                     |
| `src/convert/adapters/solidworks/Core/Planes/ReadOffsetControl.py`  | Actual display/handle/dimension/live parameter ownership and domain                   |
| `src/convert/adapters/solidworks/Core/Planes/ReadOffsetFrame.py`    | Positive branch and full source/neutral inverse-frame reconciliation                  |
| `src/convert/adapters/solidworks/Core/Planes/OffsetPlaneParams.py`  | Actual owned parameter with typed scalar/node provenance and retained raw fields      |
| `src/convert/adapters/solidworks/Core/Planes/ProjectOffsetPlane.py` | Inventory closure and atomic final document validation/refusal                        |
| `src/convert/adapters/solidworks/Core/Planes/CheckOffsetPublic.py`  | Typed scalar/public owner and native parent/support provenance/full frame agreement   |
| `src/convert/adapters/solidworks/Core/Planes/BindOffsetPlane.py`    | Complete selected definition/control/support replacement after proof                  |
| `src/convert/adapters/solidworks/Core/Planes/RefuseOffsetPlane.py`  | Source-specific explicit native unresolved result with retained source payload        |

Shared paths, exact bounded changes:

| Path                                                             | Change                                                                                                                                   |
| ---------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| `src/interchange/__init__.py`                                    | Register the new definition for existing document serialization, without legacy changes                                                  |
| `src/interchange/document/Validation/DocumentDefValidate.py`     | One new definition branch/import                                                                                                         |
| `src/interchange/document/Validation/DocumentFeatureValidate.py` | One whole-document offset-plane graph branch/import; existing step validation stays enabled                                              |
| `src/convert/adapters/solidworks/Core/Adapter.py`                | One projection import/call at final `ProjectPartDoc` boundary; keep legacy `Planes()` unchanged                                          |
| `src/convert/adapters/freecad/Adapter.py`                        | Check `OffsetPlane` before static reference exclusion in `IsFeatureNeeded`, making its transfer required and unsupported writing refused |

The graph validator/shared call enforces the declared neutral relationships; the source adapter separately proves the actual native principal producer identity without trusting attributes. These focused files replace the old tentative three-file Core grouping, preserving declaration limits without a generic utility module. No source5 grammar, `Native.py`, ordinary plane schemas, `EnumValues`, writer definition registry or writer output code is requested.

## Atomicity and refusal

Build the replacement parameter from the actual source-owned scalar/node, retaining the current public ID from its authored label only after identity proof. Check the existing public parameter matches that exact owner, typed scalar span and value; do not choose it by value or label alone. Preserve expression/override refusal, raw flags, display caches and source spans. Replace the selected feature definition, actual parent dependency, one parameter binding and support-plane link together, then call full document validation. Preserve original source payloads and all research/unqualified/native flags.

If any selected actual offset construction fails, retain an explicit `NativeFeature` definition with source-specific diagnostic and original payload; the legacy static definition is not returned as a successful bound result. Unrelated features remain unchanged. The source-stage proof itself does not make all encountered `moFaceRefPlnData_c` instances qualified offset features.

The direct FreeCAD adapter currently ignores all reference features with native type `plane`/`sketch` before checking their definition. The proposed new branch must require a new `OffsetPlane` to be transferred, so an unsupported writer cannot silently omit it even after metadata stripping. Do not broaden existing static-reference transfer policy or implement FreeCAD output.

## Verification boundaries requested

New normal-suite integration modules, both at whole-document boundaries:

- `tests/Interchange/Document/OffsetPlaneModelTests.py`: complete independently authored neutral documents, serialization/roundtrip, live frame rebuild, unit conversion, owner/role/identity/frame/dependency contradictions, ordinary JSON identity, direct/public writer refusal including stripped metadata and zero target output
- `tests/Convert/Integration/Solidworks/OffsetPlaneReaderTests.py`: existing public parser corpus compatibility at complete-document boundary; no optional private-corpus bypass or synthetic source parser unit checks

Private three-original integration remains a source-pinned offline process through the sole PC worker: full SDK read in both B-rep modes, repeat/roundtrip, owner/source graph preservation, source5 unchanged, exact three bound definitions, three driving parameters, parent dependencies, support links and complete native frame comparisons. Actual decoded-source contradictions must target parent aliases, control owner/class/role, selected handle roster, flag/domain and inverse frame while recording one mutation and exact refusal boundary. No saved-byte patch, native job or native-oracle acceptance claim. Retain all original hashes; source-only archive transfer; full documents remain PC; explicitly whitelisted numeric/ref/class/span/hash summaries only.

Required maintained additions after approval:

- `Documentation/Changes/Solidworks/Inspection/Parts/SolidworksBoundOffsetPlane.md`
- `Documentation/Gotchas/Conversion/Solidworks/Geometry/OffsetPlaneInverseTransformUsesSourceMetres.md`
- `Documentation/Gotchas/Conversion/Freecad/OffsetPlaneReferencesRequireTransferAccounting.md`
- bounded current-reader guide update only after root releases the already-frozen source-stage guide

No feature Done status or full product acceptance follows from this bounded semantic stage. Signed/alternate-parent/held-out inputs and native converted-output measurement remain open, and native capture is currently stopped by lifecycle failures.

## Final bounded verification

Source4 has 4,843 pinned SDK files and twenty owned production paths. Three original private A/E/B files pass both public geometry modes with one bound plane/control each. Thirty actual source-graph contradiction process reads refuse through their exact specific guards and retain native custody. Twelve complete baseline/candidate process reads compare six document pairs: only the selected definition, parameter and support record change, plus the two documented offset annotations, an independently verified derived semantic fingerprint and the required absent-to-unqualified marker addition. Every other record/metadata item is equal. The canonical fingerprint functions are unchanged between the accepted baseline and candidate.

The full relevant stage suite passed 488 checks with 54 pre-existing optional-corpus skips, which are not private corpus coverage. The stage test tree is pinned to accepted9f82 plus the two new modules and exact exhaustive registry expectation repair; the active combined registry/test also retains the peer Hole definition. The source-stage registry and combined live registry hashes are recorded separately.

Unavailable typed inventory leaves unrelated ordinary documents unchanged. Only a proven selected typed offset whose semantic proof fails gets a targeted native refusal. The old schema/source stage remains immutable. No original/private CAD bytes or full documents were exported, and no new native calls or writer target outputs occurred. This proves bounded source intent only; target conversion/native acceptance and heldouts remain open.
