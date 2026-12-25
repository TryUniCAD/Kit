# Held recipe repairs

Fifteen SOLIDWORKS capture recipes were held by recorded failures. Each failure is repaired at its mechanism, so other recipes that use the same route get the repair too.

| Recipe | Cause | Repair |
| --- | --- | --- |
| `sk-dynamic-mirror` | The mirror command reports false while it works | Check the mirrored segment and its symmetric relations |
| `sk-path` | The path command reports false while it works, and a path member refuses a fixed relation | Compare path membership and fix the segments first |
| `sk-rectangle-circles-lines` | Section properties fail for crossing curves | Fall back to the exact area of the native regions |
| `sk-chamfer` | The equal-distance type ends the SOLIDWORKS process | Use two equal distances and check that they bind the chamfer to the fixed corner |
| `sk-block-instance` | A fixed relation on a block instance is ignored | Lock the angle and fix the insertion point |
| `boundary-boss`, `boundary-cut` | Insertion returns null after creating the feature | Require exactly one new boundary feature in the tree |
| `boundary-boss` | One profile was selected as a contour and the other as a sketch, which twisted the solid | Compare contour picks in model coordinates |
| `pattern-fill-perforation` | The pattern definition does not hold the real spacing or diameter | Read and edit the driving dimensions, and check the seed cuts |
| `sweep-cut` | `IsSame` fails across wrappers and reopened marks are empty | Compare persistent references |
| `sweep-thin` | SOLIDWORKS refuses an open profile for a thin solid sweep | Write the recipe with a closed circle |
| `sm-jog` | Angle, position and direction were passed in the wrong units and codes | Pass degrees, the outside offset and the flipped direction |
| `sm-lofted-bend` | The sheet metal folder owns the thickness dimension | Search the folder for the driver |
| `sm-fold`, `sm-unfold` | Several coplanar faces match the fixed face | Choose the face by its owning feature |
| `surface-filled` | Not reproduced on this revision | No direct change |

Three shared repairs came from the same runs. Showing the application no longer leaves documents visible that were opened while it was hidden. Closing a document no longer discards retained hidden documents. `sk-fillet` selects its edges directly instead of by screen position.

About 1000 lines of boundary insertion code that inferred the result from the selection are removed. The feature tree comparison replaces them.

## Release after a repair

A recipe voided twice stayed held even after an accepted repair, so the two boundary recipes were never captured again. An accepted repair now releases the earlier voids of its recipe and keeps them in `void_released`. See [the hold that outlived repairs](../../../../Gotchas/Research/Automation/VoidHoldOutlivesRepair.md).

## Effect on existing plans

The written `sweep-thin` recipe and its hash changed: the profile is a circle of 6 mm diameter with a 1 mm outside wall. A plan that pins the earlier hash must be compiled again before capture. No other recipe definition changed.

## Verification

All fifteen recipes passed the owner capture route in SOLIDWORKS 34.4.1 on the final source. The route authors and saves the part, reopens it in a fresh process, rebuilds, applies the edits and variants, reopens every saved file and runs the independent checker.

Seventeen recipes outside the held list passed the same route: `sk-fillet`, `sk-mirror`, `sk-trim`, `sk-extend`, `sk-split`, `sk-block-definition`, `sm-base-flange`, `sm-edge-flange`, `sm-flat-pattern`, `sm-sketched-bend`, `sm-hem-open`, `sm-tab`, `sweep-boss`, `sweep-surface`, `loft-boss`, `boundary-surface` and `surface-ruled-edge`. Six recipes also passed with a second set of dimensions, including `pattern-fill-perforation`, `sm-lofted-bend` and `surface-filled`.

The changed checkers were run on altered native readings. They rejected wrong hole sizes, wall geometry, fold references, jog settings and chamfer relations. Replaying retained measurements of other recipes gave the same verdicts before and after. The capture sources compile with `CompileCheck.ps1`, and the offline API preflight reports no errors.

The evidence is local qualification output. It is not a production writer claim or an owner qualification.

The related quirks are recorded for [dynamic mirror](../../../../Gotchas/Research/Recipes/Sketches/DynamicMirrorFalseReturn.md), [sketch paths](../../../../Gotchas/Research/Recipes/Sketches/SketchChainFalseReturn.md), [sketch chamfers](../../../../Gotchas/Research/Recipes/Sketches/EqualDistanceSketchChamfer.md), [block instances](../../../../Gotchas/Research/Recipes/Sketches/SketchBlockInstanceFixing.md), [crossing sketch areas](../../../../Gotchas/Research/Recipes/Sketches/CrossingSketchSectionProperties.md), [coordinate picks](../../../../Gotchas/Research/Recipes/Sketches/CoordinatePickZoom.md), [jog codes](../../../../Gotchas/Research/Recipes/SheetMetal/JogInsertionCodes.md), [sheet thickness](../../../../Gotchas/Research/Recipes/SheetMetal/SheetFolderThicknessDriver.md), [unfolded faces](../../../../Gotchas/Research/Recipes/SheetMetal/CoplanarUnfoldFaces.md), [thin sweeps](../../../../Gotchas/Research/Recipes/Surfaces/ThinSweepClosedProfile.md), [sweep sources](../../../../Gotchas/Research/Recipes/Surfaces/SweepSourceIdentity.md), [boundary insertion](../../../../Gotchas/Research/Recipes/Authoring/BoundaryInsertionResult.md), [fill patterns](../../../../Gotchas/Research/Recipes/Authoring/FillPatternDrivingDimensions.md) and [hidden documents](../../../../Gotchas/Research/Recipes/Capture/HiddenDocumentLifetime.md).

## Shutdown races

The first live batches after this change stopped on two process exit races, not on a recipe. An owned kill now waits for a process that is already exiting, and a SOLIDWORKS exit before the owned stop repeats the phase. See [the gotcha](../../../../Gotchas/Research/Workers/SolidWorks/Shutdown/ExitRacesOwnedForceStop.md).
