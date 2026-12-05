# Proposed strict Scale projection boundary

This is a proposal only. No shared production source has been edited or claimed. Root review and scope registration must precede implementation.

## Measured starting point

Accepted legacy semantic evidence remains [the Scale register](../../FusionScaleSemantics/AcceptedSource.json): revision `7a1b24503279f8e6308775fd384f4e2b61ce03e6`, two committed inputs and 114 native comparisons. The existing named version-3 Scale schema and target-style selection repair remain unchanged.

The new [read-only component probe](Evidence/ScaleProposalProbe.json) uses accepted authored source `017d714975000a2602dd724942d94bc57c4489c2`. Both real Scale files pass the unchanged `ReadMoveSketch` contract for their actual one-coincidence/two-dimension seed and the unchanged `ReadMoveAttrs` contract for complete document-owned annotations. The baseline also passes the unchanged exact schema/tail guard. The edit refuses specifically for its two ACT tail bytes. Both have zero opaque groups.

Thus the intended delivery is a complete guarded **baseline strict reader**, plus precise preserved edit refusal. It cannot promise a strict edit result while ACT tail values remain unknown. Generic operation-sequence refusal should be replaced by real Scale validation, then the exact tail refusal for the edited file. No auxiliary or tail guard may be loosened.

## Exact production path proposal

| Path                                                             | Bounded responsibility                                                                                                                                                           |
| ---------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `src/convert/adapters/Fusion/Native/Projection/ProjectVendor.py` | Add one Scale dispatch to its dedicated checked projector before the generic extrusion branch                                                                                    |
| `src/convert/adapters/Fusion/Native/Scales/SelectScale.py`       | Require the complete owned sketch→extrusion→scale sequence and return the actual source extrusion context and Scale node; leave existing selectors unchanged                     |
| `src/convert/adapters/Fusion/Native/Scales/ReadScaleGraph.py`    | Exact schema/version/no-opaque/no-slack gate; complete Scale child/dynamic/status/progenitor and checked-node census; only then invoke unchanged class/base/scope policy         |
| `src/convert/adapters/Fusion/Native/Scales/ReadScaleParams.py`   | Reciprocal model/user factor bindings, dimensionless positive uniform factor, current dependency stamps, owned cache comparison and neutral `BoundScale` dependencies            |
| `src/convert/adapters/Fusion/Native/Scales/ReadScaleTarget.py`   | Own target ModelDataRef/DRBody/recipe, component scope, source DcBody/Body, historical source-feature/body selection and start-state naming tags                                 |
| `src/convert/adapters/Fusion/Native/Scales/ReadScaleCenter.py`   | Own refPoint/descriptor/terminal chain to the actual component origin, reciprocal origin collection and cached-point agreement; refuse unsupported centers/occurrences           |
| `src/convert/adapters/Fusion/Native/Scales/CheckScaleAux.py`     | Independently derive result geometry and check exact current journal/ASM handle, source-vs-result snapshot roles, graphics/configuration/material/mass and every auxiliary owner |
| `src/convert/adapters/Fusion/Native/Scales/ProjectScale.py`      | Compose source sketch/extrusion plus live `BoundScale`, center/body selections, parameters and final body; preserve full native state and read-only writer refusal               |

No new interchange model is needed: `FeatureBoundScale.BoundScale` already retains factor parameter IDs, selected center and selected historical bodies. `GetScaleValues` already enforces positive dimensionless owned factors and linked selections. No new alias, authoring schema, recorded-byte program or production fixture data is proposed.

If the normal declaration/line policy requires another narrowly named Scale module, propose its exact path before adding it. Avoid a broad shared refactor as part of this bounded implementation.

## Existing readers to reuse

- `OrderedFeatures`, `ExtrudeContext`, graph resolution/backlink/census checks, parameter projection and unchanged base/extrusion/scope/class policy
- `ReadMoveSketch` and `ReadMoveAttrs` directly as the already verified generic seed and asset-annotation contracts; their bodies stay unchanged. These functions have Move-specific names, but their existing inputs contain only the source extrusion context or graph. No delegating wrapper is needed
- `ReadScaleData`, `ReadScaleInputs` and existing target/descriptor readers for exact already-admitted selection framing, cross-checked against the typed graph and actual owned identities
- `ReadScaleCenter`/origin/point primitives and their reciprocal component ownership checks where their input contract fits; no cached coordinate may substitute for an unresolved point reference
- `BuildScalePrism` to derive the scaled body from decoded source lines/frame/depth and live factors/center; `ReadBodyAsmRef`, `ReadAsmTable`/`ReadPrismCache` and journal liveness/tag readers for exact saved correspondence
- Existing role-aware snapshot, scene-reference, material and mass/inertia checks. Baseline uses typed `PrismSnapshot`; edit uses typed `GeometryState`. Both use `JournalModel` for the live history. Keep snapshot/source/result roles separate and reject any role that cannot be closed

Do not call the whole partial legacy reader as a strict fallback. Do not copy its `CadDocument` wholesale or suppress its diagnostics. Low-level helpers may be reused only with independently constructed, checked inputs; any raised refusal must propagate.

## Entity and auxiliary closure

The baseline's classes outside default policy are `DcScaleFeature`, `DRBody`, `DRPoint`, `ASMRecipe`, `ETCachedPoint3d`, the actual sketch rule/dimension nodes and the five existing asset-annotation classes. Each must have its exact role, field, owner, reciprocal reference, legal flag and complete class inventory checked. Merely adding these class names to a global permitted set is not a semantic implementation.

The measured scope is a single local uniform body scale, axis bindings absent, sketch-tracking list empty, one source body and component-origin center. Refuse nonuniform/sketch/occurrence/multi-body/extra-feature modes until their own complete profiles are claimed and verified. Preserve exact version/base/class-space checks and every unknown/opaque/stream-tail refusal.

The actual source sketch is underconstrained. Preserve its real one coincidence and two dimensions, actual operand identities and geometry; do not invent horizontal/vertical constraints or claim fully defined state. Annotation ledger text remains historical metadata and must not drive present factors, selections or geometry.

## Required verification

Use real committed archives through maintained integration/process boundaries and the existing full-suite planner. Proposed maintained paths are `tests/Convert/Integration/Fusion/Scale/ScaleArchiveTests.py`, `ScaleCliTests.py` and `ScaleContradictionCases.py`; they must operate on full actual archives/SDK documents, not isolated implementation mirrors.

Require baseline strict decode with exact live factor/center/history/body results, and edited strict CLI refusal specifically for retained ACT slack with no success output. Re-run the existing 114-comparison legacy replay and maintained Scale schema/API compatibility cases. Preserve legacy nonuniform/construction-point support in its existing reader and unknown-version/trailing-payload refusals.

Actual archived negative cases must cover foreign source/body/component/center ownership, wrong parameter backlink/current value/unit, stale dependency, incomplete child/class census, wrong historical state/tag/handle, unowned cached point, contradictory snapshot/graphics/configuration/material/mass data, extra active feature and unknown flags. All must refuse at the real component/CLI boundary without a partial fallback or acceptance flag removal.

Compare baseline native volume 64,000 mm³, area 11,200 mm² and bounds 80×40×20 mm using independently derived geometry. Edited semantics remain 2.1 / 74,088 mm³ / 12,348 mm² / 84×42×21 mm in the retained research replay, while strict admission stays refused for ACT slack.

Even a passing bounded strict baseline reader does not establish same-family held-out generalization, generative writing or native conversion acceptance. Keep those claims and the parent campaign unfinished.
