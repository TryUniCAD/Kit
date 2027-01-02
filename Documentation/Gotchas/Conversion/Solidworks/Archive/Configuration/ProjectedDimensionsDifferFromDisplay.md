# Projected dimensions can differ from displayed millimetres

A generated part can round-trip byte for byte even if a millimetre driver in the editable projection differs by one binary64 step from the displayed value in the native read. A relative edit of those two values may produce different targets.

The [wall reader](../../../../../../src/convert/adapters/solidworks/Core/Preparation/Readback/ReadColdShell.py) finds a length that multiplies by 0.001 to the original metre word. The [sweep reader](../../../../../../src/convert/adapters/solidworks/Core/Preparation/Readback/ReadColdDriver.py) uses division by 1000. Their [shared search](../../../../../../src/convert/adapters/solidworks/Core/Preparation/Readback/FindColdMm.py) considers short decimals first, then the unchanged display and adjacent values.

In [the Windows preview comparison](../../../../../../re/solidworks/measurements/2026/GeneratedEditPreviews01.json), both encodings of `shell-delta` display 7.375000000000001 mm and project 7.375 mm. The quick `sweep-near-zlib-ng` displays 8.642 mm and projects 8.642000000000001 mm. The original archive digests still match.

When reproducing the native request plan, multiply the plan's driver by its edit factor and use the exact projected value for undo. Retain the two inputs separately. The [preview SDK](../../../../../Changes/Commands/Parts/SolidworksPartEditPreviews.md) accepts an absolute driver value through `EditPartSizes`. For an edit relative to the portable model, take the starting value from the projection itself.
