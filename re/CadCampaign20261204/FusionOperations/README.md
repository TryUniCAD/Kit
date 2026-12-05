# Saved operation semantics

`DecodeOperations.py` reads current values and relationships from the native typed entity graph. It decodes five selected operation kinds across ten committed baseline and edited files: body translation, rectangular and circular pattern, body mirror and face offset. It does not reconstruct features from the historical authoring-call attribute.

```sh
.venv/bin/python re/CadCampaign20261204/FusionOperations/DecodeOperations.py --output /tmp/KitFusionOperationsNew
```

Choose an unused output outside the checkout. `--root` selects the checkout and `--ground-truth` selects the independent observation manifest. `--reader-root` optionally selects an immutable authored-source snapshot containing `src/`; input files still come from `--root`. The command verifies native file hashes, exact local reference classes, reciprocal parameter ownership, current binding/model/user quantities and repeat-decode bytes before publishing. Parameter expressions support named user dependencies or verified numeric literals with units; unknown expression forms refuse. Imported reader modules, JSON and compressed Fusion vocabularies, tool bytes and the source revision are pinned. The 64 MiB input limit is checked before decoding.

`GroundTruth.json` contains sanitized native phase-B definition readbacks with original report hashes and source revisions. It supplies comparison targets only. The decoded operation definitions, live parameter chains, source feature/body identities, mirror plane and pattern axes come from the archived records. Changing a native observation does not change the decoded value; it causes refusal.

| Meaning             | Saved field and reference path                                                                                                                                                              |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Body translation    | `DcMoveFeature.dcMoveMatrix` → `DcMoveMatrix.translateX/Y/Z` → bound model parameters; the resulting translation must also match every entry of `moveTransform`                             |
| Rectangular pattern | `rPatternBaseData` → `DcRectangularPatternData.rCountUParam/rCountVParam/dirU`; `rUDirMR` provides the normalized direction; the selected `EntityRecipe` resolves the actual source feature |
| Circular pattern    | `DcCircularPatternData.rCountUParam/rAngle/rAxisDir`; occurrence identities and their backlinks must agree with the driving count                                                           |
| Body mirror         | `DcMirrorPatternData.Combine` and its selected `WorkPlane`; origin and oriented normal derive from the plane's own origin and basis; body selection follows the source `DRBody.refBodies`   |
| Face offset         | `DcOffsetFacesFeature.rParamDistance` → live bound model/user parameter; face topology selection remains unresolved                                                                         |

Length quantities convert native centimetres to millimetres. Angles retain radians. Translation retains design coordinates; arbitrary move methods and coordinate spaces refuse. The selected mirror seed width remains a model dimension owned by the seed, rather than a parameter invented on the mirror feature.

## Verification and remaining work

[Evidence/SemanticReport.json](Evidence/SemanticReport.json) records 166 independent field comparisons across ten files. Each file was decoded twice with identical semantic output. The move changes from 10 to 15 mm, rectangular count from two to three, circular count from four to three, offset from two to three mm and mirror seed width from 40 to 42 mm. Definitions and source-reference chains are retained in the individual semantic documents.

[Evidence/ProcessChecks.json](Evidence/ProcessChecks.json) records three actual command processes: the real ten-file decode succeeds, an altered native count refuses and an altered input hash refuses. Both refusals publish no output directory.

This is partial semantic knowledge, not a fully decoded feature. Every output names its unfinished domains: complete field ownership and legal variants, final journal/snapshot topology, same-family heldouts and native acceptance of a generated conversion. This decoder leaves the offset input-face definition unprojected. The separate [input-selection study](../FusionSelectionSemantics/README.md) now resolves its exact face and the chamfer input edge through full historical ownership; that study does not silently expand this decoder's output. No strict admission gate, production reader, writer or qualification metadata was weakened. No feature or project item is Done.
