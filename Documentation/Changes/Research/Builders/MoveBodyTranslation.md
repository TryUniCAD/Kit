# Translation-only move-body catalogue builder

The written `move-body` recipe now has a qualification-only SOLIDWORKS builder for `family:bodytransform:move-bodies`.
It authors an editable 40 x 20 x 10 mm SeedBody and translates it along +X.
The baseline is 10 mm, with the written driving edit to 15 mm.
The bounded input domain is 5 to 20 mm; the qualification requests are 5, 10, 12.5 and 20 mm.

## Behavior and usage

Select `--capture-mode qualification` with the supplied `CatalogueMoveBody/Cases.json` through the existing catalogue research pipeline.
Baseline and inch display-unit variants use the same metre-valued native definition.
The builder selects exactly one named seed body with selection mark 1 and creates a typed `MoveCopyBody` feature.
Native definition witnesses retain the transform type, translation axes, copy flag, selected-body roster and reference dependencies.
Inactive copy-count and rotation-origin metadata are recorded without assuming their defaults.

Independent predictions require one body, volume 8000 mm3, centre of mass `[20 + dx, 10, 5]` mm and bounds `[dx, 0, 0]` to `[40 + dx, 20, 10]` mm.
The seed sketch, three named driving seed dimensions, feature dependency and live movement owner remain mandatory.
The normal pipeline performs driving edits, restoration and fresh-process reopen measurements with healthy controls.

Rotation, copying, Y/Z translation, arbitrary seeds, discovery/holdout scheduling, portable semantics and product conversion acceptance remain unsupported or unverified.
The written 90-degree Z rotation remains an explicit unsupported variation.
Other registered recipes retain their original modes and strict checks.

## Verification

The actual installed-interop compile-only process initially rejected the interface-valued `AccessSelections` argument.
After the explicit document-class cast, baseline, inch and compiled selector checks passed: 3 checks in 9.14 seconds, without launching CAD.
The shared process compatibility run passed 158 checks in 214.56 seconds. A final recipe-specific native entrypoint guard then passed the targeted compiler-selector checks: 3 in 8.72 seconds. Native qualification remains pending.
See the [interop gotcha](../../../Gotchas/Research/Workers/SolidWorks/Transforms/MoveSelectionDocumentClass.md).

Official API contracts: [InsertMoveCopyBody2](https://help.solidworks.com/2022/English/api/sldworksapi/SOLIDWORKS.Interop.sldworks~SOLIDWORKS.Interop.sldworks.IFeatureManager~InsertMoveCopyBody2.html), [transform type](https://help.solidworks.com/2025/english/api/sldworksapi/SOLIDWORKS.Interop.sldworks~SOLIDWORKS.Interop.sldworks.IMoveCopyBodyFeatureData~TransformType.html), and [transform enumeration](https://help.solidworks.com/2026/English/api/swconst/SolidWorks.Interop.swconst~SolidWorks.Interop.swconst.swMoveCopyBodyFeatureTransformType_e.html).

## Delivery provenance

PR509 applies only the move-body task onto the remote inward-shell builder dependency. Original native qualification remains bound to composed source00e5c6; this different delivery revision has no fresh native acceptance. Current delivery process verification and remote review remain pending. Full delivery ownership metadata is retained in `re/automation/Acceptance/CatalogueMoveBody/DeliveryTask.json`.

The delivery also records [canonical planning source pins](../../../Gotchas/Research/Planning/Provenance/CanonicalPlanningSourcePins.md) and [planning claim source limits](../../../Gotchas/Research/Planning/Provenance/PlanningClaimSourceBudget.md). These repairs retain the existing review limits and strict reconstruction rules.
