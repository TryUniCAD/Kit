# Thin wall side is independent from axial reversal

Reversing the extrusion depth does not reverse the saved wall-side mode. The campaign's negative-depth cases retain wall mode 1. Its one-direction mode-0 cases instead occur on a different support basis. Conflating those controls changes the wall's center of mass even when volume remains correct.

Read wall mode from the owned ThinSpec and axial reversal from the separate end-condition field. Apply the wall interval to the directed sketch line's local perpendicular, then transform through the actual support frame. Apply signed depth along the frame normal independently. Midplane wall mode splits wall width; it does not make the axial extrusion symmetric.

[The public 40-file verification](../../../../../re/CadCampaign20261204/SolidWorksThinSemantics/Loader/ThinIntent/Implementation/Evidence/Intent.json) compares both controls, world bounds and center of mass independently against native measurements. Existing single-wall modes derive geometry from the first wall control while retaining the second live parameter. This does not qualify an isolated second-wall edit or two-direction wall mode.
