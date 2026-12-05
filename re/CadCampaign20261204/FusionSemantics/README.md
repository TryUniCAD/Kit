# Hole and chamfer semantic correlation

This research command correlates six exact native files with sanitized API measurements from the campaign's source-pinned phase A/B capture. It does not project a neutral document, qualify a strict decode, generate geometry, or claim a completed feature.

Run from the campaign checkout with Python 3.14:

```sh
.venv/bin/python re/CadCampaign20261204/FusionSemantics/Correlate.py --output /tmp/KitFusionSemanticCorrelationNew
```

Choose an unused output outside the checkout. `--root` selects the checkout and `--ground-truth` selects the bounded six-file manifest. The command checks each input hash, parses it with the existing `ReadDocument`, checks current native field values, and emits six typed correlation documents, a combined report and a hash receipt. Imported reader modules and format data are pinned in the report; revision and source/data stability are checked during execution. Native-file or native-value mismatches refuse before publishing an output directory.

`GroundTruth.json` contains source-file hashes, public native definition values, final body volume/center, timeline names and pointers into the original reports. It includes raw-report/receipt hashes but no home paths or authoring call ledger. The original reports remain external research evidence. This derivative does not claim that its SHA equals the original report SHA.

| Source chain | Established observation |
| --- | --- |
| `DcHoleFeature.rHoleDiameter/rHoleDepth` → `DcDoubleParameter.parameter` → `Parameter.expression` → named user `Parameter` | Current values, names, expressions, units and feature ownership match both baseline and edited API readback |
| `DcHoleFeature.rDRMultipleOrigins[0]` → `DRPoint.point3d` | Centimetres scaled to millimetres match the saved API hole position |
| `DcHoleFeature.rTipAngle` → `DcDoubleParameter.value` | The flat-bottom baseline retains the measured angle in radians |
| `DcChamferFeature.rChamferData[0]` → `DcChamferData.chamferDistanceOneParam/chamferDistanceTwoParam` | Current distance bindings match each edited native model |
| `DcChamferData.bflip/bIsComputeChain` | These match the API edge-set flip and tangent-chain fields; global `isTangentPropagation` is distinct |
| `DcCreationOrderFeatures.representationFeatures` | The real sketch, seed extrusion and third feature retain their saved order and names |

Record continuations are merged by object identity before reading inherited fields, matching the existing native graph's field aggregation. In particular, the sketch history name falls back to the referenced `MSketch.userName` when its feature name is empty.

## Unfinished boundaries

The seed has one origin coincidence and two driving dimensions. The existing constrained-rectangle projection expects five geometric rules. Do not invent horizontal/vertical constraints to make this source fit that profile.

The stored hole normal is positive Z while measured drilling is negative Z for this baseline. Support orientation and flip behavior need independent contrasts. The command retains both values without inventing a general direction rule.

The typed chamfer selection chain reaches `BrepRef`/`ASMRecipe`; complete edge-to-topology mapping remains unqualified. `native_input_edges_mm` is API ground truth, not a decoded-edge claim. Likewise, `native_direction` is API ground truth.

Final `JournalModel` histories and snapshot geometry require their own projection and validation. Mass-cache agreement does not prove a geometry derivation. All opaque spans, including the root-owned API attribute prerequisite, are reported by identity, length and hash. No opaque span is silently discarded.

Existing hole/chamfer member schemas already parse. The missing semantic work is dedicated dispatch, the actual seed profile, parameter/selection ownership, final body reconstruction and same-family holdouts. The generic `HoleFeature`/`ChamferFeature` definitions also need review for complete live bindings and hole pose/tip/reference intent.

## Recorded verification

[Evidence/ProcessChecks.json](Evidence/ProcessChecks.json) binds the actual command source, reader revision, ground truth and report. Six files passed 138 comparisons. Altered input hashes and altered native values each failed the real command with no output directory. Strictly decoded features remain zero; same-family feature holdouts remain unqualified.

[Evidence/CorrelationReport.json](Evidence/CorrelationReport.json) contains the typed chains, comparisons, exact imported-module/data pins and unresolved inventory. [Evidence/Receipt.json](Evidence/Receipt.json) binds its bytes. These are research-stage correlation artifacts, not production acceptance evidence.
