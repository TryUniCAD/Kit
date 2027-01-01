# Saved sketch slots, circular patterns and arc lengths

The saved ResolvedFeatures reader now follows four sketch records that previously stopped the typed walk:

- `sgSlot_c` entries in the slot manager, with their axis, axis point, two sides and two caps
- `sgArcLenDist` arc length dimensions, with their display and dimension handle
- inline `sgCircularPattern` records and their `sgCircularPattCon` links, used by sketch polygons and circular patterns
- the `sgCircularPattCntDim` count dimension, with its integer parameter, display and handle

Every record is admitted only on the saved source path at schema 1. The cold writer path keeps its existing refusals. The packed binary64 display guard admits the arc length and circular count displays, which use the same base display serializer as the displays it already accepted.

## Evidence

Field order, widths and class versions come from static analysis of the installed version 19000 sketch module. The layouts were frozen on one set of saves before a second set was read. Values were then compared with separate native measurements of the same saves:

- straight slots with a width dimension (16 saves): member ids, coordinates, construction state and the width
- arc lengths: the linked arc and end points, the parameter name and value, and radius times sweep
- polygons: the closed ring of six links, the circle, the centre and the diameter driver
- circular patterns: the instance count of 6, the links, the seed and the 60 degree spacing

This revision was compared with base `218701b09e` on 797 retained saves of 167 feature recipes:

| Measure                                  | Base | This change |
| ---------------------------------------- | ---: | ----------: |
| Saves whose typed walk completes         |  226 |         270 |
| Saves that completed before and now stop |      |           0 |
| Saves whose public document changed      |      |           0 |

The 44 added saves cover straight, centerpoint and arc slots, arc length dimensions, polygons and one circular pattern.

## Limits

All 797 saves are exposed training evidence. This is not held-out validation, native acceptance or writer support. A completed walk means that every byte of the stream has an owner. It does not mean that the feature is available in the public document, which is unchanged.

Native values were not compared for the other nine slot saves, including all six arc slots. Those saves only show that the walk completes. The order of the two caps does not identify the start of the axis. See [the slot gotcha](../../../../Gotchas/Solidworks/Archive/Sketches/SlotCapOrder.md).

The evidence does not cover:

- deleted slots or more than one slot in a sketch
- polygons with a side count other than six
- open patterns, patterns with several seeds, or linear patterns, which are still refused
- the integer parameter override branch

The meaning of `quadrant`, `patt_head_pos`, `xscale`, `yscale`, `multiplier` and `auto_points` rests on the loader alone. Altering them was not detected by any native comparison. See [the pattern record gotcha](../../../../Gotchas/Solidworks/Archive/Sketches/PolygonsUseCircularPatterns.md).
