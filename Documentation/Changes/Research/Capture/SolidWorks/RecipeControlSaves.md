# Recipe control saves

A rule learned from a capture needs more than a baseline. One save must change a real setting of the target feature, and one must change only the display unit. Twenty-nine SOLIDWORKS recipes lacked one or both. All now have the inch save, and fifteen gain a driving edit. Three already had an edit, and eleven have no usable driving setting.

| Recipe | Driving edit | Inch save |
| --- | --- | --- |
| `combine-add`, `combine-subtract` | Operation changes to common | Added |
| `combine-common` | Operation changes to add | Added |
| `delete-body` | Delete changes to keep | Added |
| `delete-face` | Delete changes to fill | Added |
| `delete-fill-face`, `delete-patch-face` | Fill or patch changes to delete only | Added |
| `chamfer-distance-distance` | First distance, 3 to 4 mm | Added |
| `chamfer-vertex` | First distance | Added |
| `fillet-face`, `fillet-asymmetric` | Radius | Added |
| `curve-helix` | Height | Added |
| `curve-spiral` | Pitch | Added |
| `curve-composite` | Path moves to three other edges | Added |
| `curve-ref-points` | A third point is added | Added |
| `chamfer-face-face`, `chamfer-offset-face`, `cosmetic-thread-blind` | Existing edit | Added |
| `boundary-surface`, `fillet-full-round`, nine `curve-project-*` recipes | None | Added |

## Recipes without a driving edit

- `boundary-surface` refuses every definition change, even an empty one, and has no driving dimension. See [the gotcha](../../../../Gotchas/Research/Recipes/Authoring/BoundarySurfaceDefinitionWriteback.md).
- `fillet-full-round` has no radius setting. The three selected faces determine it.
- The projected curves have only a direction setting. The API help states that it is ignored when all target faces lie on the same side of the sketch, which is the case here.

## How it works

`RecipeControls.py` describes one driving setting: its owner, field, default, allowed values and edited value. The recipe program, expected geometry, binding and edit follow from it. `ControlContract.cs` holds the matching native table, checks that an edit or unit variant changes nothing else in the program, writes the setting and reads it back from the feature definition.

A setting is either a length within a range or one of a few legal values. Lengths join the planned parameters, so `chamfer-vertex`, `fillet-face`, `fillet-asymmetric`, `curve-helix` and `curve-spiral` now have two training and two validation cases. Option values, and the first distance of `chamfer-distance-distance`, stay outside the plan as `edit_domains`. Those recipes keep their single structure case, which the live registry can capture again without a changed plan and which the chamfer study still reads.

The checker requires the driven value, its owner and the display unit in every save, and the geometry that the value predicts. For every recipe with an edit it also requires the same feature names, types, order and suppression in the edited, restored and reopened readings. Only the flat pattern sketch folder may change its position, because SOLIDWORKS moves it between rebuilds.

A face fill that stops working in a SOLIDWORKS process now repeats the phase in a fresh one. See [the gotcha](../../../../Gotchas/Research/Workers/SolidWorks/Operations/FaceFillStopsWorking.md).

## Capturing them in the live registry

A deployment alone recaptures only the five recipes with new planned cases. The registry replaces their frozen structure plan when the owner starts. The other twenty-four are already reported, so an accepted repair record in `Repairs/Ready.json` must name them. Its commit must be contained in the deployed capture revision.

The compiled cases of all twenty-nine recipes changed, so their earlier readings do not match the new source. The chamfer correlation study has no matching case until `chamfer-distance-distance` is captured again.

## Verification

The owner capture route ran in SOLIDWORKS 34.4.1 on source copies of this branch, outside the live registry.

- All twenty-nine recipes passed with their edit, inch, restored and reopened saves. The five recipes with new planned cases ran at one validation set of dimensions in the final round.
- Seven unrelated recipes passed as controls: `sm-hem-open`, `sk-fillet`, `pattern-fill-perforation`, `move-face`, `surface-filled`, `boundary-boss` and `copy-body`.
- One injected face fill failure was repeated in a fresh process, and `delete-face` then passed. Two processes in the final rounds exited by themselves and were also repeated.
- In the live registry run 28 of the twenty-nine recipes were captured. `delete-face` was held because its saved fill failed to rebuild, as `surface-filled` had been before. Fresh processes rebuilt both saves, so the rebuild check now reports the lost face fill and the phase is repeated.
- With that change `surface-filled`, `delete-face`, `delete-fill-face` and `delete-patch-face` passed. One forced and two natural fill failures were each repeated in a fresh process.
- Retained live measurements of the recipes that did not change give the same verdict with the old and new checkers.
- Altered copies of the new readings, such as a wrong edited value, unit or feature tree, were all rejected.

The evidence is local qualification output. It is not a production writer claim or an owner qualification.

Other quirks found here: [combine sources](../../../../Gotchas/Research/Recipes/Authoring/CombineSourceWriteback.md), [vertex chamfer distances](../../../../Gotchas/Research/Recipes/Authoring/VertexChamferDistanceOrder.md) and [composite curve segment counts](../../../../Gotchas/Research/Recipes/Readback/CompositeCurveSegmentCount.md).

## Further insert controls

[Editable inserts](InsertDisplayControls.md) now derive their unit variant
from the definition readback and argument bindings.
