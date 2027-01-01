# The driving angle owns no sketch length

A dimension edit on an extrusion may require moving a sketch point or a selection. The generated revolutions use D1 only as an angular driver. The feature references the parameter ID without copying its numeric value. The construction line sets the direction independently.

Keep the selected line, sketch frame and end ownership intact. Change only the positive radian parameter and rebuild the sector around the signed axis. Using a negative angle for the reversed Top case would reverse it twice. The [263° case](../../../../../../re/solidworks/measurements/2026/PrincipalRevolveEdits01.json) crosses a half turn and checks the signed centroid against both historical observations.

[SDK usage and limits](../../../../../Changes/Commands/Parts/SolidworksRevolveEdits.md)
