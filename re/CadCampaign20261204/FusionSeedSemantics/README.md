# Fusion seed semantic investigation

The existing broad `ReadFusionDoc` already preserves the actual selected seed constraints. Do not duplicate its sketch reader or weaken the strict two-feature rectangle projection. The production fix in `SketchPrimitive.py` preserves native origins as construction points and retains per-entity constraint flags separately from whole-sketch solver acceptance.

## Run

```sh
.venv/bin/python re/CadCampaign20261204/FusionSeedSemantics/InspectSeeds.py --output /private/tmp/KitFusionSeedInspection
```

Use a new external output directory. `InputScope.json` pins all 18 native archives and the corresponding independently retained observations from ten native phase reports. The process binds every Python and JSON source file, its own source hash and the scope hash. Unrecognized classes retain explicit GUID identities in the research graph; this does not add production aliases or qualify unknown feature semantics.

The retained inspection passed 334 native/typed comparisons and 866 SDK sketch-fragment comparisons. Sixteen rectangular seeds retain exactly one coincidence and two driving dimensions. Their vertical driver measures the right side. The two circular seeds retain their separate fixed-centre and diameter semantics. No axis constraints are fabricated.

## Final geometry results

Eleven current-state journal geometries pass existing planar ownership, topology, curve, ring and placement checks. Independently integrated volume and first moments match native measurements. Aggregate bounds and each body's volume, bounds, vertex, edge and face counts also match. Native mass-cache values are not inputs to these calculations.

| Archive | Bodies | Volume mm3 | Centre mm | Aggregate bounds mm |
| --- | --- | --- | --- | --- |
| ChamferBaseline.f3d | 1 | 7970 | 19.9272271016, 9.9661229611, 5 | [[0.0, 0.0, 0.0], [40.0, 20.0, 10.0]] |
| ChamferDistanceDistanceEditDistanceXMm.f3d | 1 | 7968.5 | 19.9237058418, 9.96442241325, 5 | [[0.0, 0.0, 0.0], [40.0, 20.0, 10.0]] |
| ChamferDistanceDistanceEditDistanceYMm.f3d | 1 | 7968.5 | 19.9235740729, 9.96462006651, 5 | [[0.0, 0.0, 0.0], [40.0, 20.0, 10.0]] |
| MirrorBodyBaseline.f3d | 2 | 16000 | 0, 10, 5 | [[-40.0, 0.0, 0.0], [40.0, 20.0, 10.0]] |
| MirrorBodyEditSeedWidthMm.f3d | 2 | 16800 | 0, 10, 5 | [[-42.0, 0.0, 0.0], [42.0, 20.0, 10.0]] |
| MoveBodyBaseline.f3d | 1 | 8000 | 30, 10, 5 | [[10.0, 0.0, 0.0], [50.0, 20.0, 10.0]] |
| MoveBodyEditDxMm.f3d | 1 | 8000 | 35, 10, 5 | [[15.0, 0.0, 0.0], [55.0, 20.0, 10.0]] |
| OffsetFaceBaseline.f3d | 1 | 9600 | 20, 10, 6 | [[0.0, 0.0, 0.0], [40.0, 20.0, 12.0]] |
| OffsetFaceEditDistanceMm.f3d | 1 | 10400 | 20, 10, 6.5 | [[0.0, 0.0, 0.0], [40.0, 20.0, 13.0]] |
| ScaleBodyBaseline.f3d | 1 | 64000 | 40, 20, 10 | [[0.0, 0.0, 0.0], [80.0, 40.0, 20.0]] |
| ScaleBodyEditScaleFactor.f3d | 1 | 74088 | 42, 21, 10.5 | [[0.0, 0.0, 0.0], [84.0, 42.0, 21.0]] |

Seven curved archives remain refused at the planar reader's single-outer-loop guard: three hole files, two linear-pattern files and two circular-pattern files. This refusal is preserved; no loop or curved surface is skipped.

`Evidence/Inspection.json` contains exact graph identities, fields, neutral seed fragments, per-comparison numbers and explicit refusals. `Evidence/SourcePins.json` contains the exact source file hashes. `ProcessChecks.json` records the maintained whole-archive integration, negative-archive and compatibility checks.

[The projection contract](ProjectionContract.md) specifies how to reuse the existing seed component and project verified final planar bodies while retaining every remaining ownership, snapshot and semantic gate. Snapshot correspondence, complete feature definitions/selections, same-family holdouts, writing and native output acceptance remain open. No feature is claimed fully decoded.
