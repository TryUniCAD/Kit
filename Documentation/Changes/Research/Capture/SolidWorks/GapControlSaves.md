# Gap control saves

Three groups of unread SOLIDWORKS fields waited for saves that change one real setting of the target feature. Six more recipes had an edit, but only of a supporting sketch or plane. This change adds what was missing.

| Recipe | What was missing | Added |
| --- | --- | --- |
| `plane-coincident` | Edit of the plane | Top face changes to bottom face |
| `plane-mid` | Edit of the plane | Top and bottom faces change to two side faces |
| `plane-parallel` | Edit of the plane | Vertex changes to one 10 mm lower |
| `plane-perpendicular` | Edit of the plane | Midpoint changes to the end vertex |
| `plane-projected` | Edit of the plane | A second projected sketch point |
| `plane-tangent` | Edit of the plane | Moves to the other side of the cylinder |
| `curve-helix-revolution` | A third way to define a helix | New recipe: pitch and revolutions, with a pitch edit and an inch save |
| `extrude-up-to` | Edit of the extrusion | Merged result changes to separate bodies |
| `mirror-body` | Edit of the mirror | Separate bodies change to one merged body |
| `split-body` | Edit of the split, inch save | Kept bodies change to consumed bodies, inch save |
| `surface-planar` | Edit of the surface, inch save | Boundary changes to a second sketch, inch save |
| `sweep-boss` | Edit of the sweep, inch save | No twist changes to 90 degrees, inch save |

The existing edits of these recipes stay.

## Recipes left alone

- `chamfer-distance-distance`, `chamfer-face-face`, `chamfer-offset-face`, `chamfer-vertex`, `curve-helix` and `curve-spiral` already have both saves in the live registry. Their gaps still wait because the gap workers read a capture list frozen on 22 December, before those saves existed. The list must be frozen again.
- The curve gap has one more need. Its best lead is a number equal to the helix definition type, but the two recipes give only two values. `curve-helix-revolution` gives a third.
- `ref-com` has no driving edit. Its reference point has no feature data. See [the gotcha](../../../../Gotchas/Research/Recipes/Authoring/CenterMassReferencePoint.md).

## How it works

Every new setting is a choice between listed values and stays outside the capture plan, so no planned case changed. `AddControl` gives a recipe such a setting beside the edits it has. `AddedControl.cs` checks the setting, its owner, its edit and the unit save. It then hands the rest of the case to the contract that recipe had before. For these five recipes it also checks that every edit changes only its own value.

`curve-helix-revolution` is pinned in its own source file, so the pins of the existing recipes do not move. See [the gotcha](../../../../Gotchas/Research/Recipes/Authoring/QualificationScopeCollision.md).

## Captures that must be repeated

`extrude-up-to`, `mirror-body`, `split-body`, `surface-planar`, `sweep-boss` and the six plane recipes have new compiled cases. `curve-helix-revolution` has never been captured. An accepted repair record must name the recipes that are already reported.

The default case of `extrude-up-to` is also a component of `assembly-concentric-face-qualification`, so that recipe now names the new case. It has no live registry capture.

## Verification

All checks ran offline. No SOLIDWORKS process was started.

- The capture tool compiles. API preflight reports no errors.
- No capture plan changed. The compiled cases of 190 recipes are byte-identical. `parabola-focus-7` is reserved and was left out.
- The native contracts accept all 417 compiled part cases and reject all 1,109 single-value alterations of the changed ones.
- Live readings of unchanged cases give the same verdict with the old and new checkers.
- Synthetic edited readings pass, and the baseline is refused as the edit and the edit as the baseline.

A live run must still prove that SOLIDWORKS accepts, reads back, restores and reopens each new edit with the same feature tree. It must also show how a merged body, a consumed split and a twisted side face are really reported.

Quirks found here: [plane edits](../../../../Gotchas/Research/Recipes/Authoring/ConstraintPlaneEdits.md), [sweep twist](../../../../Gotchas/Research/Recipes/Authoring/SweepTwistAndThinEdits.md), [planar surface boundary](../../../../Gotchas/Research/Recipes/Authoring/PlanarSurfaceBoundaryEdit.md) and [split bodies](../../../../Gotchas/Research/Recipes/Authoring/SplitFeaturePreview.md).
