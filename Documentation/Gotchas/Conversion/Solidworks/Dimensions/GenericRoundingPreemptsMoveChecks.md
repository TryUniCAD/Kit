# Generic rounding can bypass move ownership checks

A metric move should bind a rounded coordinate only after the move reader verifies its feature owner and scalar identity.
The generic length reader could bind D1 first, leaving the correct 13.125 mm value with no source stream.
The move reader preserves existing bindings, so duplicate XML names and a mismatched feature owner could also pass through.
A datum with the same label could acquire the move coordinate.

Keep rounded D1 through D3 lengths for moves and datums out of the generic sketch rounding path.
The move reader checks matching owners and records the resolved stream.
The exact-value and inch paths remain separate.

The [move process check](../../../../../tests/Convert/Solidworks/Core/MoveMetric/MoveMetricProcessTests.py) reproduced the missing stream before the fix.
All 13 synthetic modes passed after the change, as did the [inch diameter check](../../../../../tests/Convert/Solidworks/Core/InchIndex/RoundedDiameterTests.py).
These checks exercise the offline reader only.
