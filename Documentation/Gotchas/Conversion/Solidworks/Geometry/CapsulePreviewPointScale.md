# Tangent checks depend on the coordinate scale

Six points that satisfy a metre-based comparison can fail a second calculation in millimetres. Translating a shallow slope to a centre height of 1 m and a radius of 20 mm puts the top endpoint at 1020 mm. The coordinate precision allowance after conversion can be smaller than the original allowance expressed in the new units.

The preview first checks the original file digest, depth change and complete sketch in the authenticated projection. Convert its six metre pairs to public millimetres once for the boundary, as the reader does. The [edit cases](../../../../../tests/Convert/Solidworks/CapsuleEdits/CapsuleDepthTests.py) cover two slopes through an independent depth change and undo.

See the [change and evidence](../../../../Changes/Commands/Parts/SolidworksCapsuleDepth.md).
