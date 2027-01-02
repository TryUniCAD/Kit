# Straight slot edge precision

A positive centre spacing just above the planar join threshold can fall below it after placement. For a horizontal slot starting at 0.125 mm, a spacing of 1.0000000000000002 × 10⁻⁸ mm rounds to a separation of about 9.999999995 × 10⁻⁹ mm. The planar threshold is 10⁻⁸ mm.

Depth can also raise the edge tolerance. At 2⁵⁰ mm the [spatial edge rule](../../../../../../src/convert/Geometry/Extrude/Trimmed/TrimEdge.py) allows 2 mm. A 1 mm straight edge then falls within the tolerance even when the planar coordinates are exact.

Use the maximum tolerance from the built solid and check the actual separations of the four joins and two centres, together with the requested dimensions. The [slot cases](../../../../../../tests/Convert/Solidworks/StraightSlots/SlotPreviewTests.py) include both refusals.
