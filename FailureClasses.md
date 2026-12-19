# SolidWorks registry failure classes

The 2026-12-19T22:31:25.628+00:00 g2 summary reports **168 recipes**, with **40 qualified, 53 structural reads, 2 partial, 20 held and 53 pending**. The owner records native acceptance as `not_established`. The pending recipes have a prior failed receipt. Pending entries preserve any newly charged roles without a current receipt.

The summary ran at `b5dd6c1c3804`. Source citations point to `bcbea16ac40c` on `codex/sw-owner-evidence`. The latter contains several proposed repairs that the summary predates, including the relation, guided-pattern, conic, plane and mass changes. Their presence in source does not establish a successful recapture.

Evidence paths are relative to `D:/KitRuns/SW-AUTO-PIPELINE/Registry/g2` unless otherwise shown. The ledger copy passed SQLite quick_check and was opened read-only. The charge table held 26 rejected, 238 reported, 10 charged roles. An owner charge records scheduling and does not prove that the recipe started. No native CAD process was launched for this report.

The inventory covers 1,442 current and retired capture-directory JSON files, 1,394 result JSON files and 360 native measurement files. The JSON contains 448 direct rejection receipts and 296 canary-skip receipts. A role receipt can summarize three owned worker attempts. The worker log resolves the fault when available, and the per-role receipt remains the unit of enumeration. Result copies that summarize a capture rejection are evidence for the same attempt. They do not add another rejection.

## Ranked repair groups

The primary count includes each of the 75 affected recipes once. It uses the current hold or partial result when present and the latest evidenced retired rejection when the recipe is pending. The historical count includes distinct recipes with evidence for each mechanism and may count a recipe in several groups. Historical failures for recipes with a structural read are included in the JSON.

| Recipes | Historical recipes | Shared mechanism | Failure class |
| ---: | ---: | --- | --- |
| 16 | 16 | [Sketch relation COM entry point](#relation-entry) | API entry point crash |
| 11 | 14 | [Base-flange thickening side](#sheet-side) | API argument shape |
| 9 | 18 | [Under-defined sketch at finalization](#sketch-solver) | checker lookup or shape |
| 5 | 5 | [Reference-curve segment representation](#curve-segments) | measurement source or accuracy |
| 4 | 6 | [Sketch support identity or topology witness](#sketch-support) | checker lookup or shape |
| 3 | 3 | [Guided pattern definition authoring faults](#guided-pattern-entry) | API entry point crash |
| 3 | 3 | [Sketch editing command rejected with no diagnostic](#sketch-tool-rejection) | unknown |
| 2 | 6 | [Reference-plane selection, constraint flags and target branch](#plane-contract) | API argument shape |
| 2 | 2 | [Fixed conic relation witness](#conic-constraints) | checker lookup or shape |
| 2 | 2 | [Curved-body mass accuracy](#mass-accuracy) | measurement source or accuracy |
| 2 | 2 | [Solid boundary creation returns no feature](#netblend-null) | API argument shape |
| 2 | 2 | [Pattern reference-axis witness absent from scalar matching](#pattern-axis) | reader structure |
| 2 | 2 | [Sketch block definition selection](#sketch-block) | API argument shape |
| 1 | 2 | [Native reopen rebuild rejected](#reopen-rebuild) | unknown |
| 1 | 2 | [Slot creation mode versus returned native type](#slot-semantic-type) | enum value |
| 1 | 1 | [Break-corner plane normal polarity in checker](#break-plane) | checker lookup or shape |
| 1 | 1 | [Delete-face option write keeps old mode](#delete-face-option-write) | measurement source or accuracy |
| 1 | 1 | [Boundary surface net-blend authoring fault](#patch-entry) | API entry point crash |
| 1 | 1 | [Sheet-convert tree contract](#sheet-convert-tree) | checker lookup or shape |
| 1 | 1 | [Sheet thickness edit retains the old physical thickness](#sheet-thickness-driver) | measurement source or accuracy |
| 1 | 1 | [Sketch chamfer COM fault after selecting the corner](#sketch-chamfer-entry) | API entry point crash |
| 1 | 1 | [Cut-sweep source or mode contract](#sweep-cut-source) | checker lookup or shape |
| 1 | 1 | [Thin-loft wall accessor returns misleading thickness](#thin-loft-wall) | measurement source or accuracy |
| 1 | 1 | [Thin-sweep insert or typed feature check](#thin-sweep-insert) | unknown |
| 1 | 1 | [Symmetric tolerance definition and readback](#tolerance-contract) | measurement source or accuracy |
| 0 | 27 | [Reader scalar binding or validation](#reader-scalars) | reader structure |
| 0 | 15 | [Reader feature owner or parent structure](#reader-graph) | reader structure |
| 0 | 4 | [Registry report shape and checker exception isolation](#registry-report-shape) | checker lookup or shape |
| 0 | 3 | [Combine insertion operand arrangement](#combine-operands) | API argument shape |
| 0 | 3 | [Sketch driving dimension creation or edit](#dimension-edit) | checker lookup or shape |
| 0 | 3 | [Reader sketch entity or coordinate coverage](#reader-sketch) | reader structure |
| 0 | 3 | [No attributable failure signature](#unknown) | unknown |
| 0 | 2 | [Chamfer insertion or geometry contract](#chamfer-contract) | API argument shape |
| 0 | 2 | [Delete-face mode or source witness](#delete-face-mode) | checker lookup or shape |
| 0 | 2 | [Linear and circular pattern definition authoring faults](#discrete-pattern-entry) | API entry point crash |
| 0 | 2 | [Face-edit source owner identity](#face-edit-owner) | checker lookup or shape |
| 0 | 2 | [Guided-pattern builder or reader assumed a unique item](#guided-lookup) | checker lookup or shape |
| 0 | 2 | [Native body measurements disagree with expectations](#native-body-measurement) | measurement source or accuracy |
| 0 | 2 | [Surface editable definition and topology readback](#surface-length) | measurement source or accuracy |
| 0 | 2 | [Native COM fault without a member trace](#unknown-fault) | API entry point crash |
| 0 | 1 | [Break-corner historical chamfer mode](#break-insert-mode) | enum value |
| 0 | 1 | [Native dimension prompt blocked progress](#capture-modal) | capture infrastructure |
| 0 | 1 | [Linked-dimension ownership and display identity](#linked-driver) | checker lookup or shape |
| 0 | 1 | [Center-of-mass point native accessor](#mass-reference) | measurement source or accuracy |
| 0 | 1 | [Mirror pattern insertion selection](#mirror-insert) | API argument shape |
| 0 | 1 | [Ordinate dimension native grouping](#ordinate-roster) | checker lookup or shape |
| 0 | 1 | [Split-body regeneration and resulting body census](#split-rebuild) | measurement source or accuracy |
| 0 | 0 | [Registry capture directory reuse](#capture-directory) | capture infrastructure |

## Evidence and proposed repairs

<a id="relation-entry"></a>
### Sketch relation COM entry point

Use the selection-based SketchAddConstraints route at every relation authoring call site and verify the resulting relation type and operands. The pinned revision changes this path. Recapture the whole family against that revision.

Source [`RelationBuild.cs:16`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/RelationBuild.cs#L16), [`RelationBuild.cs:26`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/RelationBuild.cs#L26).

Affected recipes `rel-along-axis`, `rel-coincident`, `rel-collinear`, `rel-concentric`, `rel-equal`, `rel-equal-curvature`, `rel-fixed`, `rel-horizontal`, `rel-midpoint`, `rel-normal`, `rel-parallel`, `rel-perpendicular`, `rel-pierce`, `rel-symmetric`, `rel-tangent`, `rel-vertical`.

Representative receipt `Captures/rel-along-axis/Retired/20261219T221137Z/structure.json`.

<a id="sheet-side"></a>
### Base-flange thickening side

Centralize sheet seed creation around a measured positive-side flange contract. Resolve the reverse-thickness/direction settings in the sketch frame and verify floor and thickness before any downstream sheet feature.

Source [`SheetBaseProgram.cs:52`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SheetBaseProgram.cs#L52), [`SheetBaseProgram.cs:56`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SheetBaseProgram.cs#L56), [`SheetBaseProgram.cs:63`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SheetBaseProgram.cs#L63).

Affected recipes `sm-bend-lines`, `sm-cross-break`, `sm-edge-flange`, `sm-flat-config`, `sm-flat-pattern`, `sm-flatten`, `sm-fold`, `sm-jog`, `sm-sketched-bend`, `sm-tab`, `sm-unfold`.

Representative receipt `Captures/sm-bend-lines/Retired/20261219T164741Z/structure.json`.

<a id="sketch-solver"></a>
### Under-defined sketch at finalization

In the shared sketch finalizer, identify remaining solver-free degrees of freedom by entity and point, then constrain only those while preserving edit drivers and verify fully-defined state. The messages establish solver status 2. They do not identify a common creation argument.

Source [`SolidWorksCapture.cs:163`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/SolidWorksAuthoring/SolidWorksCapture.cs#L163), [`SolidWorksCapture.cs:187`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/SolidWorksAuthoring/SolidWorksCapture.cs#L187), [`SketchBuild.cs:456`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L456).

Affected recipes `sk-circular-pattern`, `sk-extend`, `sk-mirror`, `sk-rotate`, `sk-segment`, `sk-split`, `sketch-open`, `tangent-arc`, `three-point-arc`.

Representative receipt `Captures/sk-circular-pattern/Retired/20261219T182234Z/structure.json`.

<a id="curve-segments"></a>
### Reference-curve segment representation

Replace the edge-only acceptance path with one segment adapter that records raw COM type, resolves usable curve or edge geometry, and verifies native segment count and trim for all reference-curve kinds. Zero typed edges alone cannot distinguish absent data from interface filtering.

Source [`CurveProgram.cs:79`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/CurveProgram.cs#L79), [`CurveProgram.cs:87`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/CurveProgram.cs#L87), [`CurveProgram.cs:114`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/CurveProgram.cs#L114).

Affected recipes `curve-composite`, `curve-helix`, `curve-ref-points`, `curve-spiral`, `curve-xyz`.

Representative receipt `Captures/curve-composite/structure.json`.

<a id="sketch-support"></a>
### Sketch support identity or topology witness

Verify the support through a common native identity and frame witness and report the failed predicate. For sketch-region comparisons, also record the matched loop roster and area before changing any expectation.

Source [`CheckSketch.py:148`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/CheckSketch.py#L148), [`CheckSketch.py:162`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/CheckSketch.py#L162), [`CheckConvertFaceEdges.py:29`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/CheckConvertFaceEdges.py#L29), [`CheckFaceSketch.py:34`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/CheckFaceSketch.py#L34).

Affected recipes `sk-convert`, `sketch-3d`, `sketch-construction`, `sketch-on-face`.

Representative receipt `Captures/sk-convert/Retired/20261219T172619Z/structure.json`.

<a id="guided-pattern-entry"></a>
### Guided pattern definition authoring faults

Route guided patterns through a shared preselected-seed authoring contract, avoid the removed PatternFeatureArray setter, and bracket remaining setters/CreateFeature with member-level diagnostics. Treat a specific remaining setter as unconfirmed until its trace identifies it.

Source [`GuidedPatternProgram.cs:48`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/GuidedPatternProgram.cs#L48), [`GuidedPatternProgram.cs:62`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/GuidedPatternProgram.cs#L62), [`GuidedPatternProgram.cs:73`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/GuidedPatternProgram.cs#L73).

Affected recipes `pattern-curve`, `pattern-sketch`, `pattern-table`.

Representative receipt `Captures/pattern-curve/structure.json`.

<a id="sketch-tool-rejection"></a>
### Sketch editing command rejected with no diagnostic

Use a shared sketch-command precondition and readback wrapper that reports active sketch, selected operand types and marks, command return, and resulting entities. The three commands are different API members.

Source [`SketchBuild.cs:150`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L150), [`SketchBuild.cs:167`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L167), [`SketchBuild.cs:195`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L195).

Affected recipes `sk-dynamic-mirror`, `sk-path`, `sk-trim`.

Representative receipt `Captures/sk-dynamic-mirror/Retired/20261219T164721Z/structure.json`.

<a id="plane-contract"></a>
### Reference-plane selection, constraint flags and target branch

Use a shared marked-plane constraint preflight that verifies location as well as orientation. For perpendicular planes verify the live midpoint from percentage-along-curve, and for tangent planes verify the intended side explicitly. The exact flag or operand is specific to the plane construction.

Source [`ReferenceBuild.cs:17`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Reference/ReferenceBuild.cs#L17), [`ReferenceBuild.cs:171`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Reference/ReferenceBuild.cs#L171), [`ReferenceBuild.cs:182`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Reference/ReferenceBuild.cs#L182), [`ReferenceVerify.py:126`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Reference/ReferenceVerify.py#L126).

Affected recipes `plane-perpendicular`, `plane-tangent`.

Representative receipt `Captures/plane-perpendicular/Retired/20261219T221137Z/structure.json`.

<a id="conic-constraints"></a>
### Fixed conic relation witness

Validate native fixed constraints on the defining points and segment geometry together. Use the common conic witness added at 35ac85bd and verify both conic types on fresh receipts.

Source [`SketchBuild.cs:336`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L336), [`CheckSketch.py:201`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/CheckSketch.py#L201).

Affected recipes `parabola`, `partial-ellipse`.

Representative receipt `Captures/parabola/structure.json`.

<a id="mass-accuracy"></a>
### Curved-body mass accuracy

Use one high-accuracy native mass measurement for curved-body verification, preserving the independent surface-derived error bound. Commit 5fcc214d records relative discrepancies of approximately 7e-5 for centerline loft and 2.5e-6 for asymmetric fillet.

Source [`SolidWorksCapture.cs:605`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/SolidWorksAuthoring/SolidWorksCapture.cs#L605), [`CheckCircularLoft.py:24`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/CheckCircularLoft.py#L24), [`CheckFixedFillet.py:64`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/CheckFixedFillet.py#L64).

Affected recipes `fillet-asymmetric`, `loft-centerline`.

Representative receipt `Captures/fillet-asymmetric/structure.json`.

<a id="netblend-null"></a>
### Solid boundary creation returns no feature

Replace the trial argument matrix with one typed, documented net-blend selection and argument adapter. Verify each direction selection and feature type immediately. The failing operand or flag remains a hypothesis.

Source [`LoftProgram.cs:62`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/LoftProgram.cs#L62), [`LoftProgram.cs:76`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/LoftProgram.cs#L76), [`LoftProgram.cs:82`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/LoftProgram.cs#L82).

Affected recipes `boundary-boss`, `boundary-cut`.

Representative receipt `Captures/boundary-boss/structure.json`.

<a id="pattern-axis"></a>
### Pattern reference-axis witness absent from scalar matching

Compare resolved reference-axis geometry through one typed axis witness, including whether the finite endpoints are stored or derived, and keep spacing and count checks independent. Prove endpoint equivalence on both pattern families before upgrading the result.

Source [`FeaturePatternProgram.cs:59`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/FeaturePatternProgram.cs#L59), [`FeaturePatternProgram.cs:121`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/FeaturePatternProgram.cs#L121), [`RegistryQualification.py:421`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/InferenceGrid/Authoring/Independent/RegistryQualification.py#L421), [`RegistryQualification.py:594`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/InferenceGrid/Authoring/Independent/RegistryQualification.py#L594), [`RegistryQualification.py:614`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/InferenceGrid/Authoring/Independent/RegistryQualification.py#L614).

Affected recipes `pattern-circular`, `pattern-linear`.

Representative receipt `Results/f9b8e21a2167-b5dd6c1c/pattern-circular.json`.

<a id="sketch-block"></a>
### Sketch block definition selection

Create block definitions through one active-sketch selection contract and verify a single returned definition before inserting instances. The retired receipts do not isolate which creation variant rejected the selection.

Source [`SketchBlockProgram.cs:34`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBlockProgram.cs#L34), [`SketchBlockProgram.cs:39`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBlockProgram.cs#L39), [`SketchBlockProgram.cs:43`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBlockProgram.cs#L43).

Affected recipes `sk-block-definition`, `sk-block-instance`.

Representative receipt `Captures/sk-block-definition/Retired/20261219T182234Z/structure.json`.

<a id="reopen-rebuild"></a>
### Native reopen rebuild rejected

Add per-feature rebuild error and warning capture to the common reopen path so a rebuild rejection carries the failing feature and cause.

Source [`ProgramPhases.cs:66`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/ProgramPhases.cs#L66), [`CatalogueReliability.py:67`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/CatalogueReliability.py#L67).

Affected recipes `surface-filled`.

Representative receipt `Captures/surface-filled/Retired/20261219T164748Z/structure.json`.

<a id="slot-semantic-type"></a>
### Slot creation mode versus returned native type

Centralize the named slot creation enum and its semantic geometry witness. Verify arc through-point and center geometry before accepting any native type aliases. One receipt reports type 2 for the requested three-point route with kind 3.

Source [`SketchBuild.cs:338`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L338), [`SketchBuild.cs:344`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L344), [`SketchBuild.cs:347`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L347).

Affected recipes `three-point-arc-slot`.

Representative receipt `Captures/three-point-arc-slot/Retired/20261219T164800Z/structure.json`.

<a id="break-plane"></a>
### Break-corner plane normal polarity in checker

Compare plane incidence and unoriented plane normal separately from the already oriented face normal. The captured plane has normal [0,0,-1] at z=1 mm, the source face normal is [0,0,1], and type, distance and source ownership agree.

Source [`SheetBreakCornerProgram.cs:57`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SheetBreakCornerProgram.cs#L57), [`CheckSheetBreakCorner.py:49`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/CheckSheetBreakCorner.py#L49), [`CheckSheetBreakCorner.py:55`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/CheckSheetBreakCorner.py#L55).

Affected recipes `sm-break-corner`.

Representative receipt `Captures/sm-break-corner/training_a.json`.

<a id="delete-face-option-write"></a>
### Delete-face option write keeps old mode

Verify the documented named mode against the typed feature after insert and rebuild through one delete-face mode adapter. Report and hold when both insertion and ModifyDefinition preserve the old mode.

Source [`FaceDeleteProgram.cs:56`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/FaceDeleteProgram.cs#L56), [`FaceDeleteProgram.cs:65`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/FaceDeleteProgram.cs#L65).

Affected recipes `delete-fill-face`.

Representative receipt `Captures/delete-fill-face/structure.json`.

<a id="patch-entry"></a>
### Boundary surface net-blend authoring fault

Use the same boundary operand preflight for surface and solid authoring, with per-call traces bracketing the surface InsertNetBlend2 call and a documented surface argument contract. Verify with a marked two-direction control before restoring retries.

Source [`PatchProgram.cs:59`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/PatchProgram.cs#L59), [`PatchProgram.cs:63`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/PatchProgram.cs#L63).

Affected recipes `boundary-surface`.

Representative receipt `Captures/boundary-surface/structure.json`.

<a id="sheet-convert-tree"></a>
### Sheet-convert tree contract

Use the typed conversion feature and its owned sheet structure for the tree witness, and print actual and expected tree when the comparison fails. Determine whether authoring or the expectation differs before changing the contract.

Source [`SheetConvertProgram.cs:58`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SheetConvertProgram.cs#L58), [`CheckSheetConvert.py:23`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/CheckSheetConvert.py#L23).

Affected recipes `sm-convert`.

Representative receipt `Captures/sm-convert/Retired/20261219T164742Z/structure.json`.

<a id="sheet-thickness-driver"></a>
### Sheet thickness edit retains the old physical thickness

Resolve the effective sheet thickness owner through typed sheet and flange data after rebuild, and use that one shared resolver for write and physical readback. The receipt shows 0.001 m and zero matching display dimensions, so value-only fallback cannot succeed.

Source [`SheetParametersProgram.cs:54`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SheetParametersProgram.cs#L54), [`SheetParametersProgram.cs:59`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SheetParametersProgram.cs#L59), [`ProgramEdit.cs:49`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/ProgramEdit.cs#L49).

Affected recipes `sm-parameters`.

Representative receipt `Captures/sm-parameters/training_a.json`.

<a id="sketch-chamfer-entry"></a>
### Sketch chamfer COM fault after selecting the corner

Trace the typed CreateChamfer boundary and validate its selection and enum against the installed API before enabling the call for sketch-corner recipes.

Source [`SketchBuild.cs:173`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L173).

Affected recipes `sk-chamfer`.

Representative receipt `Captures/sk-chamfer/Retired/20261219T182234Z/structure.json`.

<a id="sweep-cut-source"></a>
### Cut-sweep source or mode contract

Record and compare path, profile and cut flags individually in the shared sweep checker, keeping native parent and geometry checks active.

Source [`CutSweepProgram.cs:41`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/CutSweepProgram.cs#L41), [`CheckCutSweep.py:40`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/CheckCutSweep.py#L40).

Affected recipes `sweep-cut`.

Representative receipt `Captures/sweep-cut/Retired/20261219T164752Z/structure.json`.

<a id="thin-loft-wall"></a>
### Thin-loft wall accessor returns misleading thickness

Use the unique driving wall dimension as the native thickness witness and cross-check physical geometry. Commit 5fcc214d records a zero accessor value for a 1 mm wall.

Source [`CircularLoftProgram.cs:58`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/CircularLoftProgram.cs#L58), [`CircularLoftProgram.cs:66`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/CircularLoftProgram.cs#L66), [`CheckCircularLoft.py:47`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/CheckCircularLoft.py#L47).

Affected recipes `loft-thin`.

Representative receipt `Captures/loft-thin/structure.json`.

<a id="thin-sweep-insert"></a>
### Thin-sweep insert or typed feature check

Capture the marked profile/path, typed insert return, and added feature census separately at the sweep insertion boundary. The combined check cannot tell whether creation returned null or the feature type differed.

Source [`ThinSweepProgram.cs:41`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/ThinSweepProgram.cs#L41), [`ThinSweepProgram.cs:42`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/ThinSweepProgram.cs#L42).

Affected recipes `sweep-thin`.

Representative receipt `Captures/sweep-thin/Retired/20261219T164753Z/structure.json`.

<a id="tolerance-contract"></a>
### Symmetric tolerance definition and readback

Use one shared tolerance writer and verifier that normalizes symmetric magnitude from the native API and checks the named enum, configuration and saved state. Do not infer the failed predicate from the legacy combined message.

Source [`SketchBuild.cs:280`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L280), [`SketchBuild.cs:285`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L285), [`CheckSketch.py:326`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/CheckSketch.py#L326).

Affected recipes `dim-tolerance`.

Representative receipt `Captures/dim-tolerance/structure.json`.

<a id="reader-scalars"></a>
### Reader scalar binding or validation

Match native controls and facts to typed, owned parameters with units and exact persisted values. Require held-out congruence and eliminate ambiguous owner/name candidates before promoting any match.

Source [`RegistryQualification.py:305`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/InferenceGrid/Authoring/Independent/RegistryQualification.py#L305), [`RegistryQualification.py:348`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/InferenceGrid/Authoring/Independent/RegistryQualification.py#L348), [`RegistryQualification.py:396`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/InferenceGrid/Authoring/Independent/RegistryQualification.py#L396), [`RegistryQualification.py:614`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/InferenceGrid/Authoring/Independent/RegistryQualification.py#L614).

Representative historical receipt `Results/9a69314af94f/center-rectangle.json`.

<a id="reader-graph"></a>
### Reader feature owner or parent structure

Compare feature identity and resolved graph parents, accounting for consumed sketches and principal datums in one graph normalizer. Preserve failures when no native/reader counterpart can be established.

Source [`RegistryQualification.py:569`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/InferenceGrid/Authoring/Independent/RegistryQualification.py#L569), [`RegistryQualification.py:616`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/InferenceGrid/Authoring/Independent/RegistryQualification.py#L616).

Representative historical receipt `Results/532f8d7fc557/centerline.json`.

<a id="registry-report-shape"></a>
### Registry report shape and checker exception isolation

Use one versioned report boundary for dict and list parameter bindings and reject malformed checker results per case with explicit field diagnostics. Registry.log records a KeyError that interrupted a batch and two legacy list-versus-map crashes.

Source [`RegistryQualification.py:348`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/InferenceGrid/Authoring/Independent/RegistryQualification.py#L348), [`RegistryQualification.py:637`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/InferenceGrid/Authoring/Independent/RegistryQualification.py#L637), [`CheckSketch.py:186`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/CheckSketch.py#L186).

Representative historical receipt `Results/76a41af47203/centerline.json`.

<a id="combine-operands"></a>
### Combine insertion operand arrangement

Use one operation-aware native body selection adapter and verify a fresh body census, selection marks and created feature for add, common and subtract.

Source [`CombineProgram.cs:62`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/CombineProgram.cs#L62), [`CombineProgram.cs:72`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/CombineProgram.cs#L72).

Representative historical receipt `Captures/combine-add/Retired/20261219T121414Z/structure.json`.

<a id="dimension-edit"></a>
### Sketch driving dimension creation or edit

Verify a uniquely owned native driver after dimension creation and expose driver state, requested value and readback status during edits.

Source [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96), [`ProgramEdit.cs:115`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/ProgramEdit.cs#L115).

Representative historical receipt `Captures/pattern-circular/Retired/20261219T174505Z/enumerated_0.json`.

<a id="reader-sketch"></a>
### Reader sketch entity or coordinate coverage

Use a shared transformed sketch entity census keyed by owner and curve kind, preserving construction state and all curve geometry. Run native/decoded comparison across the whole affected sketch census.

Source [`RegistryQualification.py:526`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/InferenceGrid/Authoring/Independent/RegistryQualification.py#L526), [`RegistryQualification.py:608`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/InferenceGrid/Authoring/Independent/RegistryQualification.py#L608).

Representative historical receipt `Results/98ec22a8c080-1878ec66/centerpoint-arc-slot.json`.

<a id="unknown"></a>
### No attributable failure signature

Carry a typed stage, failed member or predicate and offending values into the receipt before choosing a repair.

Source [`RegistryQualification.py:285`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/InferenceGrid/Authoring/Independent/RegistryQualification.py#L285), [`RegistryQualification.py:637`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/InferenceGrid/Authoring/Independent/RegistryQualification.py#L637).

Representative historical receipt `Captures/rel-fixed/Retired/20261219T164701Z/structure.json`.

<a id="chamfer-contract"></a>
### Chamfer insertion or geometry contract

Centralize chamfer mode and distance forwarding at the native construction boundary, and verify feature type and offset geometry before using it as a seed.

Source [`FaceDeleteProgram.cs:44`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/FaceDeleteProgram.cs#L44), [`FixedChamferProgram.cs:29`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/FixedChamferProgram.cs#L29), [`CheckFixedChamfer.py:31`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/CheckFixedChamfer.py#L31).

Representative historical receipt `Captures/chamfer-distance-distance/Retired/20261219T115108Z/structure.json`.

<a id="delete-face-mode"></a>
### Delete-face mode or source witness

Verify delete-face mode and source identity independently after rebuild using one typed feature-data witness, and report which predicate differs from the intended operation.

Source [`FaceDeleteProgram.cs:56`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/FaceDeleteProgram.cs#L56), [`FaceDeleteProgram.cs:58`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/FaceDeleteProgram.cs#L58), [`CheckFaceDelete.py:30`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/CheckFaceDelete.py#L30).

Representative historical receipt `Captures/delete-face/Retired/20261219T132850Z/structure.json`.

<a id="discrete-pattern-entry"></a>
### Linear and circular pattern definition authoring faults

Use the direct native pattern inserts behind one marked seed and axis selection contract. The pinned revision already does this and the snapshot has measurements for both patterns.

Source [`FeaturePatternProgram.cs:62`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/FeaturePatternProgram.cs#L62), [`FeaturePatternProgram.cs:66`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/FeaturePatternProgram.cs#L66), [`FeaturePatternProgram.cs:69`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/FeaturePatternProgram.cs#L69).

Representative historical receipt `Captures/pattern-circular/Retired/20261219T184401Z/enumerated_0.json`.

<a id="face-edit-owner"></a>
### Face-edit source owner identity

Use persistently matched seed-face identity through topology changes, with one common verifier for owner equality and an independent geometry check.

Source [`FaceEditProgram.cs:86`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/FaceEditProgram.cs#L86), [`CheckFaceEdit.py:42`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/CheckFaceEdit.py#L42).

Representative historical receipt `Captures/move-face/Retired/20261219T113445Z/training_a.json`.

<a id="guided-lookup"></a>
### Guided-pattern builder or reader assumed a unique item

Replace anonymous Single calls with a typed selector that records candidate identities and the expected owner. The old exception does not identify which Single call failed.

Source [`GuidedPatternProgram.cs:35`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/GuidedPatternProgram.cs#L35), [`GuidedPatternProgram.cs:80`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/GuidedPatternProgram.cs#L80).

Representative historical receipt `Captures/pattern-curve/Retired/20261219T164659Z/structure.json`.

<a id="native-body-measurement"></a>
### Native body measurements disagree with expectations

Compare body count, units, mass source and geometry witness independently in the native measurement contract so a mismatch can be traced before altering a builder.

Source [`SolidWorksCapture.cs:605`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/SolidWorksAuthoring/SolidWorksCapture.cs#L605), [`CatalogueReliability.py:67`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/CatalogueReliability.py#L67).

Representative historical receipt `Captures/revolve-thin/Retired/20261219T121415Z/training_a.json`.

<a id="surface-length"></a>
### Surface editable definition and topology readback

Use a single typed surface owner resolver and verify changed physical geometry after a length edit. Keep a driver fallback tied to the exact feature, and record which owner or geometric property failed.

Source [`ExtendSurfaceProgram.cs:72`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/ExtendSurfaceProgram.cs#L72), [`OffsetSurfaceProgram.cs:72`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/OffsetSurfaceProgram.cs#L72).

Representative historical receipt `Captures/surface-extend/Retired/20261219T132851Z/training_a.json`.

<a id="unknown-fault"></a>
### Native COM fault without a member trace

Retain the first failed COM member, HRESULT and last passed step in the role receipt. A server-fault HRESULT alone does not identify a shared member.

Source [`DesktopRecovery.py:137`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/DesktopRecovery.py#L137), [`CatalogueReliability.py:67`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/CatalogueReliability.py#L67).

Representative historical receipt `Captures/boundary-surface/Retired/20261219T133848Z/structure.json`.

<a id="break-insert-mode"></a>
### Break-corner historical chamfer mode

Use the documented named break-corner chamfer enum across authoring and validation and verify that the operation removes material. The backlog records the historical 2 to 1 correction.

Source [`SheetBreakCornerProgram.cs:57`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SheetBreakCornerProgram.cs#L57), [`SheetBreakCornerProgram.cs:70`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SheetBreakCornerProgram.cs#L70).

Representative historical receipt `Captures/sm-break-corner/Retired/20261219T182234Z/training_a.json`.

<a id="capture-modal"></a>
### Native dimension prompt blocked progress

Make the owner watchdog detect and report the specific native modal and recover the owned attempt under the existing owner controls. Preserve the prompt and scope evidence in the retry receipt.

Source [`DesktopRecovery.py:106`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/DesktopRecovery.py#L106), [`SketchBuild.cs:275`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L275).

<a id="linked-driver"></a>
### Linked-dimension ownership and display identity

Resolve linked driving dimensions by native linked name and endpoint ownership through one shared matcher, and require a unique owner while preserving the peer relationship.

Source [`SketchBuild.cs:273`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L273), [`ProgramEdit.cs:60`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/ProgramEdit.cs#L60), [`ProgramEdit.cs:85`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/ProgramEdit.cs#L85).

Representative historical receipt `Captures/dim-linked/Retired/20261219T113445Z/training_a.json`.

<a id="mass-reference"></a>
### Center-of-mass point native accessor

Resolve the native center-of-mass feature and point through one verified typed lookup, with independent mass-center comparison and identity retained when the feature has no parent.

Source [`MassReferenceProgram.cs:52`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/MassReferenceProgram.cs#L52), [`RegistryQualification.py:569`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/InferenceGrid/Authoring/Independent/RegistryQualification.py#L569).

Representative historical receipt `Captures/ref-com/Retired/20261219T115108Z/training_a.json`.

<a id="mirror-insert"></a>
### Mirror pattern insertion selection

Use a marked mirror seed and plane selection helper with returned or newly added typed feature readback.

Source [`FeaturePatternProgram.cs:50`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/FeaturePatternProgram.cs#L50), [`FeaturePatternProgram.cs:52`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/FeaturePatternProgram.cs#L52).

Representative historical receipt `Captures/pattern-mirror/Retired/20261219T164700Z/structure.json`.

<a id="ordinate-roster"></a>
### Ordinate dimension native grouping

Verify the ordinate group as a datum plus driving member dimensions using one group-level witness, including the native dimension type.

Source [`CheckSketch.py:280`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/CheckSketch.py#L280).

Representative historical receipt `Captures/dim-ordinate/Retired/20261219T132850Z/structure.json`.

<a id="split-rebuild"></a>
### Split-body regeneration and resulting body census

Use the shared driving-edit path to rebuild consumers and remeasure the complete body roster before accepting a split edit.

Source [`BodyOpsProgram.cs:70`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/BodyOpsProgram.cs#L70), [`ProgramEdit.cs:105`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/ProgramEdit.cs#L105), [`CheckBodyOps.py:17`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/CheckBodyOps.py#L17).

Representative historical receipt `Captures/split-body/Retired/20261219T132851Z/training_a.json`.

<a id="capture-directory"></a>
### Registry capture directory reuse

Allocate and record a fresh owned output directory before charging and launching a batch. Preserve failed attempts for recovery.

Source [`RegistryQualification.py:291`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/InferenceGrid/Authoring/Independent/RegistryQualification.py#L291), [`PrepareBatch.py:159`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/PrepareBatch.py#L159).

## Unattributed infrastructure and recovered failures

- Legacy Rows expected a dict for parameter_bindings and received a list. A separate batch aborted on CheckSketch point-key (15, 10, 0). The log does not name a recipe. `D:/KitRuns/SW-AUTO-PIPELINE/Registry.log`
- PrepareBatch rejected a directory that was not fresh and outside the checkout. The log does not name a recipe. `D:/KitRuns/SW-AUTO-PIPELINE/Registry.log`
- 13:30 entry records a 40 minute Make Dimension Driven? dialog. Recipe was subsequently read. `D:/KitRuns/SW-AUTO-PIPELINE/RegistryBacklog.md`

## Non-qualified recipe inventory

Pending rows keep the current owner stage beside the latest available rejection. Full messages, capture-tool pins, worker log snippets, associated measurement paths and older results are in [FailureClasses.json](FailureClasses.json).

| Recipe | Current status and stage | Builder | Latest failure stage and API or check | Evidence and message |
| --- | --- | --- | --- | --- |
| `boundary-boss` | held / capture | `LoftPairBuild` [`LoftProgram.cs:52`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/LoftProgram.cs#L52) | baseline_authoring / IFeatureManager.InsertNetBlend2 · [netblend-null](#netblend-null) | catalogue case failed at baseline_authoring: System.InvalidOperationException: Create loft feature returned none for boundary boss sketch/111/data/picked/none;sketch/111/bare/picked/none;sketch/201/data/picked/none;sketch/201/bare/picked/none… `Captures/boundary-boss/structure.json` |
| `boundary-cut` | held / capture | `LoftPairBuild` [`LoftProgram.cs:52`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/LoftProgram.cs#L52) | baseline_authoring / IFeatureManager.InsertNetBlend2 · [netblend-null](#netblend-null) | catalogue case failed at baseline_authoring: System.InvalidOperationException: Create loft feature returned none for boundary cut sketch/311/data/picked/none;sketch/311/bare/picked/none;contour/311/data/picked/none;contour/311/bare/picked/none `Captures/boundary-cut/structure.json` |
| `boundary-surface` | held / capture | `SquarePatchBuild` [`PatchProgram.cs:45`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/PatchProgram.cs#L45) | capture / IFeatureManager.InsertNetBlend2 (candidate after successful direction selection) · [patch-entry](#patch-entry) | catalogue group first exhausted three owned attempts; inspect D:\KitRuns\SW-AUTO-PIPELINE\Registry\g2\Batches\8fe671f81a0823d2\Native\first-gxu7_294 `Captures/boundary-surface/structure.json` |
| `centerline` | read / structure | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/centerline.json` |
| `centerpoint-arc-slot` | read / structure | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/centerpoint-arc-slot.json` |
| `centerpoint-straight-slot` | read / structure | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/centerpoint-straight-slot.json` |
| `chamfer-distance-distance` | read / structure | `FixedChamferBuild` [`FixedChamferProgram.cs:25`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/FixedChamferProgram.cs#L25) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/chamfer-distance-distance.json` |
| `chamfer-face-face` | read / structure | `FixedChamferBuild` [`FixedChamferProgram.cs:25`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/FixedChamferProgram.cs#L25) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/chamfer-face-face.json` |
| `chamfer-offset-face` | read / structure | `FixedChamferBuild` [`FixedChamferProgram.cs:25`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/FixedChamferProgram.cs#L25) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/chamfer-offset-face.json` |
| `chamfer-vertex` | read / structure | `FixedChamferBuild` [`FixedChamferProgram.cs:25`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/FixedChamferProgram.cs#L25) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/chamfer-vertex.json` |
| `combine-add` | read / structure | `CombineBuild` [`CombineProgram.cs:57`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/CombineProgram.cs#L57) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/combine-add.json` |
| `combine-common` | read / structure | `CombineBuild` [`CombineProgram.cs:57`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/CombineProgram.cs#L57) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/combine-common.json` |
| `combine-subtract` | read / structure | `CombineBuild` [`CombineProgram.cs:57`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/CombineProgram.cs#L57) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/combine-subtract.json` |
| `copy-body` | read / structure | `BodyOpsBuild` [`BodyOpsProgram.cs:17`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/BodyOpsProgram.cs#L17) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/copy-body.json` |
| `curve-composite` | held / capture | `CurveBuild` [`CurveProgram.cs:36`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/CurveProgram.cs#L36) | baseline_authoring / IReferenceCurve.GetSegments / GetFirstSegment / GetNextSegment in CurveMeasure · [curve-segments](#curve-segments) | catalogue case failed at baseline_authoring: System.InvalidOperationException: Reference curve segment census differs: 0 segments of 3 for CompositeCurve seen visible True; typed batch 0; legacy batch 0; selected batch 0; shown False batch 0 `Captures/curve-composite/structure.json` |
| `curve-helix` | held / capture | `CurveBuild` [`CurveProgram.cs:36`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/CurveProgram.cs#L36) | baseline_authoring / IReferenceCurve.GetSegments / GetFirstSegment / GetNextSegment in CurveMeasure · [curve-segments](#curve-segments) | catalogue case failed at baseline_authoring: System.InvalidOperationException: Reference curve segment census differs: 0 segments of 1 for Helix seen visible True; typed batch 0; legacy batch 0; selected batch 0; shown False batch 0 `Captures/curve-helix/structure.json` |
| `curve-ref-points` | held / capture | `CurveBuild` [`CurveProgram.cs:36`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/CurveProgram.cs#L36) | baseline_authoring / IReferenceCurve.GetSegments / GetFirstSegment / GetNextSegment in CurveMeasure · [curve-segments](#curve-segments) | catalogue case failed at baseline_authoring: System.InvalidOperationException: Reference curve segment census differs: 0 segments of 1 for 3DSplineCurve seen visible True; typed batch 0; legacy batch 0; selected batch 0; shown False batch 0 `Captures/curve-ref-points/structure.json` |
| `curve-spiral` | held / capture | `CurveBuild` [`CurveProgram.cs:36`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/CurveProgram.cs#L36) | baseline_authoring / IReferenceCurve.GetSegments / GetFirstSegment / GetNextSegment in CurveMeasure · [curve-segments](#curve-segments) | catalogue case failed at baseline_authoring: System.InvalidOperationException: Reference curve segment census differs: 0 segments of 1 for Helix seen visible True; typed batch 0; legacy batch 0; selected batch 0; shown False batch 0 `Captures/curve-spiral/structure.json` |
| `curve-xyz` | held / capture | `CurveBuild` [`CurveProgram.cs:36`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/CurveProgram.cs#L36) | baseline_authoring / IReferenceCurve.GetSegments / GetFirstSegment / GetNextSegment in CurveMeasure · [curve-segments](#curve-segments) | catalogue case failed at baseline_authoring: System.InvalidOperationException: Reference curve segment census differs: 0 segments of 1 for CurveInFile seen visible True; typed batch 0; legacy batch 0; selected batch 0; shown False batch 0 `Captures/curve-xyz/structure.json` |
| `delete-body` | read / structure | `BodyOpsBuild` [`BodyOpsProgram.cs:17`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/BodyOpsProgram.cs#L17) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/delete-body.json` |
| `delete-face` | read / structure | `FaceDeleteBuild` [`FaceDeleteProgram.cs:36`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/FaceDeleteProgram.cs#L36) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/delete-face.json` |
| `delete-fill-face` | held / capture | `FaceDeleteBuild` [`FaceDeleteProgram.cs:36`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/FaceDeleteProgram.cs#L36) | baseline_authoring / IFeature.ModifyDefinition / IDeleteFaceFeatureData.Options after InsertDeleteFace · [delete-face-option-write](#delete-face-option-write) | catalogue case failed at baseline_authoring: System.InvalidOperationException: Delete face option kept 0 from 0 for 2 `Captures/delete-fill-face/structure.json` |
| `delete-patch-face` | read / structure | `FaceDeleteBuild` [`FaceDeleteProgram.cs:36`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/FaceDeleteProgram.cs#L36) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/delete-patch-face.json` |
| `dim-ordinate` | read / structure | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/dim-ordinate.json` |
| `dim-tolerance` | held / capture | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | capture / IDimensionTolerance.SetValues2 / legacy setters; CheckSketch for saved readback · [tolerance-contract](#tolerance-contract) | symmetric tolerance state, type or bounds differ `Captures/dim-tolerance/structure.json` |
| `extrude-surface` | read / structure | `ExtrudeSurfaceBuild` [`ExtrudeSurfaceProgram.cs:33`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/ExtrudeSurfaceProgram.cs#L33) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/extrude-surface.json` |
| `fillet-asymmetric` | held / capture | `FixedFilletBuild` [`FixedFilletProgram.cs:16`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/FixedFilletProgram.cs#L16) | capture / CheckFixedFillet using native mass properties · [mass-accuracy](#mass-accuracy) | fillet result geometry differs `Captures/fillet-asymmetric/structure.json` |
| `fillet-face` | read / structure | `FixedFilletBuild` [`FixedFilletProgram.cs:16`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/FixedFilletProgram.cs#L16) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/fillet-face.json` |
| `fillet-full-round` | read / structure | `FixedFilletBuild` [`FixedFilletProgram.cs:16`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/FixedFilletProgram.cs#L16) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/fillet-full-round.json` |
| `loft-boss` | read / structure | `LoftPairBuild` [`LoftProgram.cs:52`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/LoftProgram.cs#L52) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/loft-boss.json` |
| `loft-centerline` | held / capture | `CircularLoftBuild` [`CircularLoftProgram.cs:44`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/CircularLoftProgram.cs#L44) | capture / CheckCircularLoft using native mass properties · [mass-accuracy](#mass-accuracy) | circular loft mass or bounds differ `Captures/loft-centerline/structure.json` |
| `loft-cut` | read / structure | `LoftPairBuild` [`LoftProgram.cs:52`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/LoftProgram.cs#L52) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/loft-cut.json` |
| `loft-surface` | read / structure | `LoftPairBuild` [`LoftProgram.cs:52`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/LoftProgram.cs#L52) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/loft-surface.json` |
| `loft-thin` | held / capture | `CircularLoftBuild` [`CircularLoftProgram.cs:44`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/CircularLoftProgram.cs#L44) | capture / CheckCircularLoft; historical thin-wall definition readback · [thin-loft-wall](#thin-loft-wall) | circular loft wall differs `Captures/loft-thin/structure.json` |
| `parabola` | held / capture | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | capture / CheckSketch / CheckFixedConic · [conic-constraints](#conic-constraints) | fixed written geometry lost its native fixing constraints `Captures/parabola/structure.json` |
| `parallelogram` | read / structure | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/parallelogram.json` |
| `partial-ellipse` | held / capture | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | capture / CheckSketch / CheckFixedConic · [conic-constraints](#conic-constraints) | fixed written geometry lost its native fixing constraints `Captures/partial-ellipse/structure.json` |
| `pattern-circular` | partial / structure | `FeaturePatternBuild` [`FeaturePatternProgram.cs:28`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/FeaturePatternProgram.cs#L28) | structure / RegistryQualification.Facts / Structure after IRefAxis.GetRefAxisParams · [pattern-axis](#pattern-axis) | pattern.axis_endpoints_m[2] — no reader scalar carries the native fact; pattern.axis_endpoints_m[5] — no reader scalar carries the native fact `Results/f9b8e21a2167-b5dd6c1c/pattern-circular.json` |
| `pattern-curve` | held / capture | `GuidedPatternBuild` [`GuidedPatternProgram.cs:35`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/GuidedPatternProgram.cs#L35) | capture / IFeatureManager.CreateDefinition succeeded; subsequent ICurveDrivenPatternFeatureData setter or CreateFeature · [guided-pattern-entry](#guided-pattern-entry) | catalogue group first exhausted three owned attempts; inspect D:\KitRuns\SW-AUTO-PIPELINE\Registry\g2\Batches\5fc70506899af4c0\Native\first-q08v16ki `Captures/pattern-curve/structure.json` |
| `pattern-linear` | partial / structure | `FeaturePatternBuild` [`FeaturePatternProgram.cs:28`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/FeaturePatternProgram.cs#L28) | structure / RegistryQualification.Facts / Structure after IRefAxis.GetRefAxisParams · [pattern-axis](#pattern-axis) | pattern.axis_endpoints_m[0] — no reader scalar carries the native fact; pattern.axis_endpoints_m[3] — no reader scalar carries the native fact `Results/f9b8e21a2167-b5dd6c1c/pattern-linear.json` |
| `pattern-mirror` | read / structure | `FeaturePatternBuild` [`FeaturePatternProgram.cs:28`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/FeaturePatternProgram.cs#L28) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/pattern-mirror.json` |
| `pattern-sketch` | held / capture | `GuidedPatternBuild` [`GuidedPatternProgram.cs:35`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/GuidedPatternProgram.cs#L35) | capture / IFeatureManager.CreateDefinition succeeded; subsequent ISketchPatternFeatureData setter or CreateFeature · [guided-pattern-entry](#guided-pattern-entry) | catalogue group first exhausted three owned attempts; inspect D:\KitRuns\SW-AUTO-PIPELINE\Registry\g2\Batches\5fc70506899af4c0\Native\first-ixo0ho2x `Captures/pattern-sketch/structure.json` |
| `pattern-table` | held / capture | `GuidedPatternBuild` [`GuidedPatternProgram.cs:35`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/GuidedPatternProgram.cs#L35) | capture / IFeatureManager.CreateDefinition succeeded; subsequent ITablePatternFeatureData setter or CreateFeature · [guided-pattern-entry](#guided-pattern-entry) | catalogue group first exhausted three owned attempts; inspect D:\KitRuns\SW-AUTO-PIPELINE\Registry\g2\Batches\5fc70506899af4c0\Native\first-j27in6iz `Captures/pattern-table/structure.json` |
| `perimeter-circle` | read / structure | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/perimeter-circle.json` |
| `plane-coincident` | read / structure | `BuildReference` [`ReferenceBuild.cs:70`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Reference/ReferenceBuild.cs#L70) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/plane-coincident.json` |
| `plane-mid` | read / structure | `BuildReference` [`ReferenceBuild.cs:70`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Reference/ReferenceBuild.cs#L70) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/plane-mid.json` |
| `plane-parallel` | read / structure | `BuildReference` [`ReferenceBuild.cs:70`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Reference/ReferenceBuild.cs#L70) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/plane-parallel.json` |
| `plane-perpendicular` | pending / charge | `BuildReference` [`ReferenceBuild.cs:70`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Reference/ReferenceBuild.cs#L70) | capture / IFeatureManager.InsertRefPlane / ReferenceVerify · [plane-contract](#plane-contract) | plane incidence: differs from independent expectation `Captures/plane-perpendicular/Retired/20261219T221137Z/structure.json` |
| `plane-projected` | read / structure | `BuildReference` [`ReferenceBuild.cs:70`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Reference/ReferenceBuild.cs#L70) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/plane-projected.json` |
| `plane-tangent` | pending / charge | `BuildReference` [`ReferenceBuild.cs:70`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Reference/ReferenceBuild.cs#L70) | capture / IFeatureManager.InsertRefPlane / ReferenceVerify · [plane-contract](#plane-contract) | plane incidence: differs from independent expectation `Captures/plane-tangent/Retired/20261219T221137Z/structure.json` |
| `plane-view` | read / structure | `BuildReference` [`ReferenceBuild.cs:70`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Reference/ReferenceBuild.cs#L70) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/plane-view.json` |
| `ref-axis` | read / structure | `BuildReference` [`ReferenceBuild.cs:70`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Reference/ReferenceBuild.cs#L70) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/ref-axis.json` |
| `ref-bounding-box` | read / structure | `BuildReference` [`ReferenceBuild.cs:70`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Reference/ReferenceBuild.cs#L70) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/ref-bounding-box.json` |
| `ref-com` | read / structure | `MassReferenceBuild` [`MassReferenceProgram.cs:46`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/MassReferenceProgram.cs#L46) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/ref-com.json` |
| `ref-csys` | read / structure | `BuildReference` [`ReferenceBuild.cs:70`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Reference/ReferenceBuild.cs#L70) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/ref-csys.json` |
| `ref-mate-reference` | read / structure | `BuildReference` [`ReferenceBuild.cs:70`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Reference/ReferenceBuild.cs#L70) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/ref-mate-reference.json` |
| `ref-plane-three-points` | read / structure | `BuildReference` [`ReferenceBuild.cs:70`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Reference/ReferenceBuild.cs#L70) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/ref-plane-three-points.json` |
| `ref-point` | read / structure | `BuildReference` [`ReferenceBuild.cs:70`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Reference/ReferenceBuild.cs#L70) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/ref-point.json` |
| `rel-along-axis` | pending / charge | `RelationBuild` [`RelationBuild.cs:52`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/RelationBuild.cs#L52) | capture / ISketchRelationManager.AddRelation (historical; pinned replacement IModelDoc2.SketchAddConstraints) · [relation-entry](#relation-entry) | catalogue group first exhausted three owned attempts; inspect D:\KitRuns\SW-AUTO-PIPELINE\Registry\g2\Batches\d16b0e63f090d2c3\Native\first-fl8qd5xy `Captures/rel-along-axis/Retired/20261219T221137Z/structure.json` |
| `rel-coincident` | pending / charge | `RelationBuild` [`RelationBuild.cs:52`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/RelationBuild.cs#L52) | capture / ISketchRelationManager.AddRelation (historical; pinned replacement IModelDoc2.SketchAddConstraints) · [relation-entry](#relation-entry) | catalogue group first exhausted three owned attempts; inspect D:\KitRuns\SW-AUTO-PIPELINE\Registry\g2\Batches\d16b0e63f090d2c3\Native\first-nu2tcsk2 `Captures/rel-coincident/Retired/20261219T221137Z/structure.json` |
| `rel-collinear` | pending / charge | `RelationBuild` [`RelationBuild.cs:52`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/RelationBuild.cs#L52) | capture / ISketchRelationManager.AddRelation (historical; pinned replacement IModelDoc2.SketchAddConstraints) · [relation-entry](#relation-entry) | catalogue group first exhausted three owned attempts; inspect D:\KitRuns\SW-AUTO-PIPELINE\Registry\g2\Batches\d16b0e63f090d2c3\Native\first-ptrp9w5b `Captures/rel-collinear/Retired/20261219T221137Z/structure.json` |
| `rel-concentric` | pending / charge | `RelationBuild` [`RelationBuild.cs:52`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/RelationBuild.cs#L52) | capture / ISketchRelationManager.AddRelation (historical; pinned replacement IModelDoc2.SketchAddConstraints) · [relation-entry](#relation-entry) | catalogue group first exhausted three owned attempts; inspect D:\KitRuns\SW-AUTO-PIPELINE\Registry\g2\Batches\d16b0e63f090d2c3\Native\first-0fm4_w3s `Captures/rel-concentric/Retired/20261219T221138Z/structure.json` |
| `rel-equal` | pending / charge | `RelationBuild` [`RelationBuild.cs:52`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/RelationBuild.cs#L52) | capture / ISketchRelationManager.AddRelation (historical; pinned replacement IModelDoc2.SketchAddConstraints) · [relation-entry](#relation-entry) | catalogue group first exhausted three owned attempts; inspect D:\KitRuns\SW-AUTO-PIPELINE\Registry\g2\Batches\d16b0e63f090d2c3\Native\first-42m6qcrp `Captures/rel-equal/Retired/20261219T221138Z/structure.json` |
| `rel-equal-curvature` | pending / charge | `RelationBuild` [`RelationBuild.cs:52`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/RelationBuild.cs#L52) | capture / ISketchRelationManager.AddRelation (historical; pinned replacement IModelDoc2.SketchAddConstraints) · [relation-entry](#relation-entry) | catalogue group first exhausted three owned attempts; inspect D:\KitRuns\SW-AUTO-PIPELINE\Registry\g2\Batches\d16b0e63f090d2c3\Native\first-06h0wf7k `Captures/rel-equal-curvature/Retired/20261219T221138Z/structure.json` |
| `rel-fixed` | pending / charge | `RelationBuild` [`RelationBuild.cs:52`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/RelationBuild.cs#L52) | capture / ISketchRelationManager.AddRelation (historical; pinned replacement IModelDoc2.SketchAddConstraints) · [relation-entry](#relation-entry) | catalogue group first exhausted three owned attempts; inspect D:\KitRuns\SW-AUTO-PIPELINE\Registry\g2\Batches\f878236c47b51074\Native\first-tufzbcot `Captures/rel-fixed/Retired/20261219T221138Z/structure.json` |
| `rel-horizontal` | pending / charge | `RelationBuild` [`RelationBuild.cs:52`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/RelationBuild.cs#L52) | capture / ISketchRelationManager.AddRelation (historical; pinned replacement IModelDoc2.SketchAddConstraints) · [relation-entry](#relation-entry) | catalogue group first exhausted three owned attempts; inspect D:\KitRuns\SW-AUTO-PIPELINE\Registry\g2\Batches\f878236c47b51074\Native\first-z_ou4zru `Captures/rel-horizontal/Retired/20261219T221138Z/structure.json` |
| `rel-midpoint` | pending / awaiting recapture | `RelationBuild` [`RelationBuild.cs:52`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/RelationBuild.cs#L52) | capture / ISketchRelationManager.AddRelation (historical; pinned replacement IModelDoc2.SketchAddConstraints) · [relation-entry](#relation-entry) | catalogue group first exhausted three owned attempts; inspect D:\KitRuns\SW-AUTO-PIPELINE\Registry\g2\Batches\f878236c47b51074\Native\first-nrajn0x3 `Captures/rel-midpoint/Retired/20261219T221138Z/structure.json` |
| `rel-normal` | pending / awaiting recapture | `RelationBuild` [`RelationBuild.cs:52`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/RelationBuild.cs#L52) | capture / ISketchRelationManager.AddRelation (historical; pinned replacement IModelDoc2.SketchAddConstraints) · [relation-entry](#relation-entry) | catalogue group first exhausted three owned attempts; inspect D:\KitRuns\SW-AUTO-PIPELINE\Registry\g2\Batches\f878236c47b51074\Native\first-5cmpfag8 `Captures/rel-normal/Retired/20261219T221138Z/structure.json` |
| `rel-parallel` | pending / awaiting recapture | `RelationBuild` [`RelationBuild.cs:52`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/RelationBuild.cs#L52) | capture / ISketchRelationManager.AddRelation (historical; pinned replacement IModelDoc2.SketchAddConstraints) · [relation-entry](#relation-entry) | catalogue group first exhausted three owned attempts; inspect D:\KitRuns\SW-AUTO-PIPELINE\Registry\g2\Batches\f878236c47b51074\Native\first-ayymqypk `Captures/rel-parallel/Retired/20261219T221138Z/structure.json` |
| `rel-perpendicular` | pending / awaiting recapture | `RelationBuild` [`RelationBuild.cs:52`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/RelationBuild.cs#L52) | capture / ISketchRelationManager.AddRelation (historical; pinned replacement IModelDoc2.SketchAddConstraints) · [relation-entry](#relation-entry) | catalogue group first exhausted three owned attempts; inspect D:\KitRuns\SW-AUTO-PIPELINE\Registry\g2\Batches\f878236c47b51074\Native\first-7t6pregt `Captures/rel-perpendicular/Retired/20261219T221138Z/structure.json` |
| `rel-pierce` | pending / awaiting recapture | `RelationBuild` [`RelationBuild.cs:52`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/RelationBuild.cs#L52) | capture / ISketchRelationManager.AddRelation (historical; pinned replacement IModelDoc2.SketchAddConstraints) · [relation-entry](#relation-entry) | catalogue group first exhausted three owned attempts; inspect D:\KitRuns\SW-AUTO-PIPELINE\Registry\g2\Batches\f878236c47b51074\Native\first-90sgydjh `Captures/rel-pierce/Retired/20261219T221139Z/structure.json` |
| `rel-symmetric` | pending / awaiting recapture | `RelationBuild` [`RelationBuild.cs:52`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/RelationBuild.cs#L52) | capture / ISketchRelationManager.AddRelation (historical; pinned replacement IModelDoc2.SketchAddConstraints) · [relation-entry](#relation-entry) | catalogue group first exhausted three owned attempts; inspect D:\KitRuns\SW-AUTO-PIPELINE\Registry\g2\Batches\f878236c47b51074\Native\first-izzer3ob `Captures/rel-symmetric/Retired/20261219T221139Z/structure.json` |
| `rel-tangent` | pending / awaiting recapture | `RelationBuild` [`RelationBuild.cs:52`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/RelationBuild.cs#L52) | capture / ISketchRelationManager.AddRelation (historical; pinned replacement IModelDoc2.SketchAddConstraints) · [relation-entry](#relation-entry) | catalogue group first exhausted three owned attempts; inspect D:\KitRuns\SW-AUTO-PIPELINE\Registry\g2\Batches\f878236c47b51074\Native\first-rm9pg2e8 `Captures/rel-tangent/Retired/20261219T221139Z/structure.json` |
| `rel-vertical` | pending / awaiting recapture | `RelationBuild` [`RelationBuild.cs:52`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/RelationBuild.cs#L52) | capture / ISketchRelationManager.AddRelation (historical; pinned replacement IModelDoc2.SketchAddConstraints) · [relation-entry](#relation-entry) | catalogue group first exhausted three owned attempts; inspect D:\KitRuns\SW-AUTO-PIPELINE\Registry\g2\Batches\f878236c47b51074\Native\first-6kkq_lsi `Captures/rel-vertical/Retired/20261219T221139Z/structure.json` |
| `revolve-surface` | read / structure | `RevolveSurfaceBuild` [`RevolveSurfaceProgram.cs:33`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/RevolveSurfaceProgram.cs#L33) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/revolve-surface.json` |
| `rotate-face` | read / structure | `FaceEditBuild` [`FaceEditProgram.cs:57`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/FaceEditProgram.cs#L57) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/rotate-face.json` |
| `sk-block-definition` | pending / awaiting recapture | `SketchBlockBuild` [`SketchBlockProgram.cs:34`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBlockProgram.cs#L34) | baseline_authoring / ISketchManager.MakeSketchBlockFromSketch / MakeSketchBlockFromSelected · [sketch-block](#sketch-block) | catalogue case failed at baseline_authoring: System.InvalidOperationException: Create native sketch block definition `Captures/sk-block-definition/Retired/20261219T182234Z/structure.json` |
| `sk-block-instance` | pending / awaiting recapture | `SketchBlockBuild` [`SketchBlockProgram.cs:34`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBlockProgram.cs#L34) | baseline_authoring / ISketchManager.MakeSketchBlockFromSketch / MakeSketchBlockFromSelected · [sketch-block](#sketch-block) | catalogue case failed at baseline_authoring: System.InvalidOperationException: Create native sketch block definition `Captures/sk-block-instance/Retired/20261219T182234Z/structure.json` |
| `sk-chamfer` | pending / awaiting recapture | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | capture / ISketchManager.CreateChamfer (candidate after successful corner selection) · [sketch-chamfer-entry](#sketch-chamfer-entry) | catalogue group first exhausted three owned attempts; inspect D:\KitRuns\SW-AUTO-PIPELINE\Registry\g2\Batches\76ada5f7a5f3c1f0\Native\first-b8wtwc4l `Captures/sk-chamfer/Retired/20261219T182234Z/structure.json` |
| `sk-circular-pattern` | pending / awaiting recapture | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | baseline_authoring / ISketch.GetConstrainedStatus in EndSketch · [sketch-solver](#sketch-solver) | catalogue case failed at baseline_authoring: System.InvalidOperationException: RecipeProfile sketch constraint status 2 segments 1,1,1,1,1,1 points 7 relations 17,57,57,57,57,57,57 `Captures/sk-circular-pattern/Retired/20261219T182234Z/structure.json` |
| `sk-convert` | pending / awaiting recapture | `ConvertFaceEdgesBuild` [`ConvertFaceEdgesProgram.cs:33`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/ConvertFaceEdgesProgram.cs#L33) | capture / CheckConvertFaceEdges · [sketch-support](#sketch-support) | converted sketch support or constraint state differs `Captures/sk-convert/Retired/20261219T172619Z/structure.json` |
| `sk-copy` | read / structure | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/sk-copy.json` |
| `sk-dynamic-mirror` | pending / awaiting recapture | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | baseline_authoring / ISketchManager.SetDynamicMirror · [sketch-tool-rejection](#sketch-tool-rejection) | catalogue case failed at baseline_authoring: System.InvalidOperationException: Enable dynamic sketch mirror `Captures/sk-dynamic-mirror/Retired/20261219T164721Z/structure.json` |
| `sk-extend` | pending / awaiting recapture | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | baseline_authoring / ISketch.GetConstrainedStatus in EndSketch · [sketch-solver](#sketch-solver) | catalogue case failed at baseline_authoring: System.InvalidOperationException: RecipeProfile sketch constraint status 2 `Captures/sk-extend/Retired/20261219T164722Z/structure.json` |
| `sk-mirror` | pending / awaiting recapture | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | baseline_authoring / ISketch.GetConstrainedStatus in EndSketch · [sketch-solver](#sketch-solver) | catalogue case failed at baseline_authoring: System.InvalidOperationException: RecipeProfile sketch constraint status 2 `Captures/sk-mirror/Retired/20261219T164723Z/structure.json` |
| `sk-move` | read / structure | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/sk-move.json` |
| `sk-path` | pending / awaiting recapture | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | baseline_authoring / ISketchManager.MakeSketchChain · [sketch-tool-rejection](#sketch-tool-rejection) | catalogue case failed at baseline_authoring: System.InvalidOperationException: Create native four-edge sketch path `Captures/sk-path/Retired/20261219T164724Z/structure.json` |
| `sk-rotate` | pending / awaiting recapture | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | baseline_authoring / ISketch.GetConstrainedStatus in EndSketch · [sketch-solver](#sketch-solver) | catalogue case failed at baseline_authoring: System.InvalidOperationException: RecipeProfile sketch constraint status 2 `Captures/sk-rotate/Retired/20261219T164728Z/structure.json` |
| `sk-scale` | read / structure | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/sk-scale.json` |
| `sk-segment` | pending / awaiting recapture | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | baseline_authoring / ISketch.GetConstrainedStatus in EndSketch · [sketch-solver](#sketch-solver) | catalogue case failed at baseline_authoring: System.InvalidOperationException: RecipeProfile sketch constraint status 2 `Captures/sk-segment/Retired/20261219T164731Z/structure.json` |
| `sk-split` | pending / awaiting recapture | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | baseline_authoring / ISketch.GetConstrainedStatus in EndSketch · [sketch-solver](#sketch-solver) | catalogue case failed at baseline_authoring: System.InvalidOperationException: RecipeProfile sketch constraint status 2 `Captures/sk-split/Retired/20261219T164733Z/structure.json` |
| `sk-trim` | pending / awaiting recapture | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | baseline_authoring / ISketchManager.SketchTrim · [sketch-tool-rejection](#sketch-tool-rejection) | catalogue case failed at baseline_authoring: System.InvalidOperationException: Trim selected line to intersection `Captures/sk-trim/Retired/20261219T164734Z/structure.json` |
| `sketch-3d` | pending / awaiting recapture | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | capture / CheckSketch · [sketch-support](#sketch-support) | standalone sketch support or constraint state differs `Captures/sketch-3d/Retired/20261219T164735Z/structure.json` |
| `sketch-closed` | read / structure | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/sketch-closed.json` |
| `sketch-construction` | pending / awaiting recapture | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | capture / CheckSketch · [sketch-support](#sketch-support) | standalone sketch profile regions or area differ `Captures/sketch-construction/Retired/20261219T164738Z/structure.json` |
| `sketch-multi` | read / structure | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/sketch-multi.json` |
| `sketch-on-face` | pending / awaiting recapture | `FaceSketchBuild` [`FaceSketchProgram.cs:33`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/FaceSketchProgram.cs#L33) | capture / CheckFaceSketch · [sketch-support](#sketch-support) | face sketch support differs `Captures/sketch-on-face/Retired/20261219T164739Z/structure.json` |
| `sketch-open` | pending / awaiting recapture | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | baseline_authoring / ISketch.GetConstrainedStatus in EndSketch · [sketch-solver](#sketch-solver) | catalogue case failed at baseline_authoring: System.InvalidOperationException: RecipeProfile sketch constraint status 2 `Captures/sketch-open/Retired/20261219T164740Z/structure.json` |
| `sm-base-flange` | read / structure | `SheetBaseBuild` [`SheetBaseProgram.cs:44`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SheetBaseProgram.cs#L44) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/sm-base-flange.json` |
| `sm-bend-lines` | pending / awaiting recapture | `SheetFlatPatternBuild` [`SheetFlatPatternProgram.cs:39`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SheetFlatPatternProgram.cs#L39) | baseline_authoring / IFeatureManager.InsertSheetMetalBaseFlange2 then IBaseFlangeFeatureData/IFeature.ModifyDefinition · [sheet-side](#sheet-side) | catalogue case failed at baseline_authoring: System.InvalidOperationException: Sheet base must thicken along +Z: floor -1 `Captures/sm-bend-lines/Retired/20261219T164741Z/structure.json` |
| `sm-break-corner` | held / capture | `SheetBreakCornerBuild` [`SheetBreakCornerProgram.cs:46`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SheetBreakCornerProgram.cs#L46) | capture / CheckSheetBreakCorner; IModelDoc2.InsertSheetMetalBreakCorner completed · [break-plane](#break-plane) | break corner native distance, source or seed differs `Captures/sm-break-corner/training_a.json` |
| `sm-convert` | pending / awaiting recapture | `SheetConvertBuild` [`SheetConvertProgram.cs:48`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SheetConvertProgram.cs#L48) | capture / CheckSheetConvert after IFeatureManager.InsertConvertToSheetMetal2 · [sheet-convert-tree](#sheet-convert-tree) | sheet conversion feature tree differs `Captures/sm-convert/Retired/20261219T164742Z/structure.json` |
| `sm-cross-break` | pending / awaiting recapture | `SheetCrossBreakBuild` [`SheetCrossBreakProgram.cs:33`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SheetCrossBreakProgram.cs#L33) | baseline_authoring / IFeatureManager.InsertSheetMetalBaseFlange2 then IBaseFlangeFeatureData/IFeature.ModifyDefinition · [sheet-side](#sheet-side) | catalogue case failed at baseline_authoring: System.InvalidOperationException: Sheet base must thicken along +Z: floor -1 `Captures/sm-cross-break/Retired/20261219T164742Z/structure.json` |
| `sm-edge-flange` | pending / awaiting recapture | `SheetEdgeFlangeBuild` [`SheetEdgeFlangeProgram.cs:34`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SheetEdgeFlangeProgram.cs#L34) | baseline_authoring / IFeatureManager.InsertSheetMetalBaseFlange2 then IBaseFlangeFeatureData/IFeature.ModifyDefinition · [sheet-side](#sheet-side) | catalogue case failed at baseline_authoring: System.InvalidOperationException: Sheet base must thicken along +Z: floor -1 `Captures/sm-edge-flange/Retired/20261219T164742Z/structure.json` |
| `sm-flat-config` | pending / awaiting recapture | `SheetFlatPatternBuild` [`SheetFlatPatternProgram.cs:39`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SheetFlatPatternProgram.cs#L39) | baseline_authoring / IFeatureManager.InsertSheetMetalBaseFlange2 then IBaseFlangeFeatureData/IFeature.ModifyDefinition · [sheet-side](#sheet-side) | catalogue case failed at baseline_authoring: System.InvalidOperationException: Sheet base must thicken along +Z: floor -1 `Captures/sm-flat-config/Retired/20261219T164744Z/structure.json` |
| `sm-flat-pattern` | pending / awaiting recapture | `SheetFlatPatternBuild` [`SheetFlatPatternProgram.cs:39`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SheetFlatPatternProgram.cs#L39) | baseline_authoring / IFeatureManager.InsertSheetMetalBaseFlange2 then IBaseFlangeFeatureData/IFeature.ModifyDefinition · [sheet-side](#sheet-side) | catalogue case failed at baseline_authoring: System.InvalidOperationException: Sheet base must thicken along +Z: floor -1 `Captures/sm-flat-pattern/Retired/20261219T164744Z/structure.json` |
| `sm-flatten` | pending / awaiting recapture | `SheetFlatPatternBuild` [`SheetFlatPatternProgram.cs:39`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SheetFlatPatternProgram.cs#L39) | baseline_authoring / IFeatureManager.InsertSheetMetalBaseFlange2 then IBaseFlangeFeatureData/IFeature.ModifyDefinition · [sheet-side](#sheet-side) | catalogue case failed at baseline_authoring: System.InvalidOperationException: Sheet base must thicken along +Z: floor -1 `Captures/sm-flatten/Retired/20261219T164744Z/structure.json` |
| `sm-fold` | pending / awaiting recapture | `SheetFoldBuild` [`SheetFoldProgram.cs:35`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SheetFoldProgram.cs#L35) | baseline_authoring / IFeatureManager.InsertSheetMetalBaseFlange2 then IBaseFlangeFeatureData/IFeature.ModifyDefinition · [sheet-side](#sheet-side) | catalogue case failed at baseline_authoring: System.InvalidOperationException: Sheet base must thicken along +Z: floor -1 `Captures/sm-fold/Retired/20261219T164744Z/structure.json` |
| `sm-jog` | pending / awaiting recapture | `SheetJogBuild` [`SheetJogProgram.cs:34`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SheetJogProgram.cs#L34) | baseline_authoring / IFeatureManager.InsertSheetMetalBaseFlange2 then IBaseFlangeFeatureData/IFeature.ModifyDefinition · [sheet-side](#sheet-side) | catalogue case failed at baseline_authoring: System.InvalidOperationException: Sheet base must thicken along +Z: floor -1 `Captures/sm-jog/Retired/20261219T164744Z/structure.json` |
| `sm-parameters` | held / capture | `SheetParametersBuild` [`SheetParametersProgram.cs:61`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SheetParametersProgram.cs#L61) | baseline_authoring / IFeature.ModifyDefinition and EnsureFeatureLength; IDimension.SetSystemValue3 was not reached · [sheet-thickness-driver](#sheet-thickness-driver) | catalogue case failed at baseline_authoring: System.InvalidOperationException: Modify native sheet parameters thickness kept 0.001 with 0 matching drivers of  `Captures/sm-parameters/training_a.json` |
| `sm-sketched-bend` | pending / awaiting recapture | `SheetSketchedBendBuild` [`SheetSketchedBendProgram.cs:34`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SheetSketchedBendProgram.cs#L34) | baseline_authoring / IFeatureManager.InsertSheetMetalBaseFlange2 then IBaseFlangeFeatureData/IFeature.ModifyDefinition · [sheet-side](#sheet-side) | catalogue case failed at baseline_authoring: System.InvalidOperationException: Sheet base must thicken along +Z: floor -1 `Captures/sm-sketched-bend/Retired/20261219T164744Z/structure.json` |
| `sm-tab` | pending / awaiting recapture | `SheetTabBuild` [`SheetTabProgram.cs:34`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SheetTabProgram.cs#L34) | baseline_authoring / IFeatureManager.InsertSheetMetalBaseFlange2 then IBaseFlangeFeatureData/IFeature.ModifyDefinition · [sheet-side](#sheet-side) | catalogue case failed at baseline_authoring: System.InvalidOperationException: Sheet base must thicken along +Z: floor -1 `Captures/sm-tab/Retired/20261219T164744Z/structure.json` |
| `sm-unfold` | pending / awaiting recapture | `SheetFoldBuild` [`SheetFoldProgram.cs:35`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SheetFoldProgram.cs#L35) | baseline_authoring / IFeatureManager.InsertSheetMetalBaseFlange2 then IBaseFlangeFeatureData/IFeature.ModifyDefinition · [sheet-side](#sheet-side) | catalogue case failed at baseline_authoring: System.InvalidOperationException: Sheet base must thicken along +Z: floor -1 `Captures/sm-unfold/Retired/20261219T164744Z/structure.json` |
| `spline` | read / structure | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/spline.json` |
| `surface-extend` | read / structure | `ExtendSurfaceBuild` [`ExtendSurfaceProgram.cs:46`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/ExtendSurfaceProgram.cs#L46) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/surface-extend.json` |
| `surface-filled` | pending / awaiting recapture | `SquarePatchBuild` [`PatchProgram.cs:45`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/PatchProgram.cs#L45) | baseline_reopen / native document rebuild · [reopen-rebuild](#reopen-rebuild) | catalogue case failed at baseline_reopen: System.InvalidOperationException: Rebuild r-8cfec84c8e2f4247a65548bb16f2e036.SLDPRT `Captures/surface-filled/Retired/20261219T164748Z/structure.json` |
| `surface-offset` | read / structure | `OffsetSurfaceBuild` [`OffsetSurfaceProgram.cs:46`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/OffsetSurfaceProgram.cs#L46) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/surface-offset.json` |
| `surface-planar` | read / structure | `PlanarSurfaceBuild` [`PlanarSurfaceProgram.cs:43`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/PlanarSurfaceProgram.cs#L43) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/surface-planar.json` |
| `sweep-boss` | read / structure | `BossSweepBuild` [`BossSweepProgram.cs:43`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/BossSweepProgram.cs#L43) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/sweep-boss.json` |
| `sweep-cut` | pending / awaiting recapture | `CutSweepBuild` [`CutSweepProgram.cs:32`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/CutSweepProgram.cs#L32) | capture / CheckCutSweep after IFeatureManager.InsertCutSwept5 · [sweep-cut-source](#sweep-cut-source) | sweep cut native sources or mode differ `Captures/sweep-cut/Retired/20261219T164752Z/structure.json` |
| `sweep-surface` | read / structure | `SurfaceSweepBuild` [`SurfaceSweepProgram.cs:32`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SurfaceSweepProgram.cs#L32) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/sweep-surface.json` |
| `sweep-thin` | pending / awaiting recapture | `ThinSweepBuild` [`ThinSweepProgram.cs:32`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/ThinSweepProgram.cs#L32) | baseline_authoring / IFeatureManager.InsertProtrusionSwept4 · [thin-sweep-insert](#thin-sweep-insert) | catalogue case failed at baseline_authoring: System.InvalidOperationException: Create typed thin sweep `Captures/sweep-thin/Retired/20261219T164753Z/structure.json` |
| `tangent-arc` | pending / awaiting recapture | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | baseline_authoring / ISketch.GetConstrainedStatus in EndSketch · [sketch-solver](#sketch-solver) | catalogue case failed at baseline_authoring: System.InvalidOperationException: RecipeProfile sketch constraint status 2 `Captures/tangent-arc/Retired/20261219T164755Z/structure.json` |
| `thicken` | read / structure | `ThickenSurfaceBuild` [`ThickenSurfaceProgram.cs:46`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/ThickenSurfaceProgram.cs#L46) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/thicken.json` |
| `three-point-arc` | pending / awaiting recapture | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | baseline_authoring / ISketch.GetConstrainedStatus in EndSketch · [sketch-solver](#sketch-solver) | catalogue case failed at baseline_authoring: System.InvalidOperationException: RecipeProfile sketch constraint status 2 `Captures/three-point-arc/Retired/20261219T164757Z/structure.json` |
| `three-point-arc-slot` | pending / awaiting recapture | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | baseline_authoring / ISketchManager.CreateSketchSlot / ISketchSlot.CreationType · [slot-semantic-type](#slot-semantic-type) | catalogue case failed at baseline_authoring: System.InvalidOperationException: Native slot type 2 width 0.006 `Captures/three-point-arc-slot/Retired/20261219T164800Z/structure.json` |
| `three-point-center-rectangle` | read / structure | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/three-point-center-rectangle.json` |
| `three-point-corner-rectangle` | read / structure | `SketchBuild` [`SketchBuild.cs:96`](https://github.com/TryUniCAD/Kit/blob/bcbea16ac40c7b398786ba14d45a70d0976a7365/re/automation/CaptureTools/Catalogue/SolidWorks/Programs/SketchBuild.cs#L96) | — | Structural tier read; no held-out scalar qualification result. `Results/f9b8e21a2167-b5dd6c1c/three-point-corner-rectangle.json` |

## Reading the evidence

A last-passed Check precedes the failing call but does not name it. The inferred boundary-surface and sketch-chamfer entry points carry that limitation. Likewise, the guided-pattern logs show definition creation completed before the fault. The exact setter or CreateFeature call is unresolved. Earlier generic worker faults with no member trace are kept as such.

The two partial patterns have successful native measurements in `Batches/f9335b4b25136df4`. Their missing fields are the nonzero axis endpoint components. The result files match spacing to `RecipeFeature/D3`. The finite count domains already use enumerated capture, so the current failure is the offline axis witness.

For break-corner, inspect `Batches/f9335b4b25136df4/Native/Caseeab7d174e45e5299/sm-break-corner/measurements.json`. Its baseline has 753.11781888 mm³ and a 4.8416 mm cut. The reopened top plane is oriented opposite to the reported source face normal and still passes through z=1 mm. The existing checker compares both against +Z.

The repair evidence is bounded to this snapshot. Qualifying a repaired class requires owner-run recapture and the required reader and native acceptance evidence for the revision under test.
