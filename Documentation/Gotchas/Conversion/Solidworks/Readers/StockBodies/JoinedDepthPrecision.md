# A millimetre detour can change the stored blind depth

A metre value divided by 0.001 and scaled back looks reversible. D01X used 0.00637 m. The [first input](../../../../../../re/solidworks/measurements/2026/JoinedBossMillimetres01.json) in millimetres became 6.369999999999999. Scaling back produced the adjacent lower double. The decimal 6.37 scaled by 0.001 produces the adjacent higher double. The header, model header, configuration and configuration manager matched in both designs. Only the first design's resolved feature digest differed.

Keep the original length and its unit on both the extrusion and D1. Apply the scale once at the native boundary. Never round the result to force a match. See the [original metre run](../../../../../../re/solidworks/measurements/2026/JoinedBossClassic01.json) and [mixed driver case](../../../../../../tests/Convert/Solidworks/JoinedBoss/JoinedUnitsTests.py).
