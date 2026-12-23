# Manager metadata does not determine body match presence

## Expectation

The saved-body reader used the resolved manager suffix and extra-field presence to decide whether a missing `BODY_MATCH` attribute was admissible.

## Actual behavior

All 20 native-built saved controls in the serial campaign omit the attribute with `cmgr_f658 = 1` and extra resolved metadata present.
The complete typed sketch, exact depth and configured output atom remain available.
The narrow metadata gate threw away that valid typed reconstruction.

## Correct handling

Read `BODY_MATCH` when present.
When absent, preserve positive equal archive match words and every independent atom, feature and geometry check.
Require the full typed prism boundary before attaching saved geometry.
Matching atom IDs alone still cannot establish a current shell.

The [repair entry](../../../../Changes/Solidworks/Inspection/Parts/SolidworksSavedEditReadback.md) links the exact regression and substitution evidence.
