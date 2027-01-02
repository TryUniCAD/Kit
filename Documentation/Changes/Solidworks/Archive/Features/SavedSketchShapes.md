# Saved sketch shapes

Fourteen SOLIDWORKS capture recipes stopped at the registry `structure` stage. This change fixes the reader causes. The matching check changes are in a separate pull request.

## Records

The saved reader now follows:

- `mo3DProfileFeature_c`, `sg3DPlane` and `sg3DPlaneHandle`, for 3D sketches
- `sgParabola` and `sgParabolaHandle`
- `sgCircularPattern`, `sgCircularPattCon`, `sgCircularPattCntDim`, `moIntegerParameter_c`, `moDisplayCircularPattCntDim_c` and `moSkDimHandleCircularPattCnt_c`
- `moCurveInFile_c`, for curves through entered points
- `sgLogG3Dim`, `moSkIntersectInfo_c` and `mo3DPlaneBackedUpData_c`
- a sketch reference that anchors to a face (`moCompFace_c`)

Records are admitted only on the saved source path at schema 1. The cold path and the writer have no new support.

## Public document

| Fact | Before | Now |
| --- | --- | --- |
| Four aligned points without lines | A rectangle with four invented lines | No lines |
| Parabola | A native `line` | An `arc_parabola` |
| Line in a 3D sketch | A native `line` without positions | A native `line` with `line_metres_3d` |
| Hidden helper line and plane in a 3D sketch | A native `line` or `reference` | Native `helper` and `plane` |
| Points of a curve through entered points | Not published | Driving lengths `Point1X`, `Point1Y`, and so on |
| Relations of a sketch with repeated circles | Not published | `native_relations` and `native_circular_patterns` |
| Inputs of a loft or sweep whose curves share a creation second | None | All of them |
| Point that refers to the part origin, in `polygon`, `sk-mirror`, `sk-dynamic-mirror` and `sk-chamfer` | A native `line` | A point with its owner |

A sketch keeps its earlier result when its markers and decoded tables disagree. The relation list is published only when every relation can be named, so an empty pattern list means that the sketch holds no circular pattern. A sketch with a linear pattern gets no list. Dimensions are not in the list, because they are published as parameters.

## Evidence

Field order, widths, class versions and version gates come from static analysis of the installed version 19000 loader. No listing is stored.

The typed walk reaches the exact end of the file for the parabola, 3D sketch, circular pattern, chamfer and point curve saves. The public values agree with the native measurements of those saves.

The registry replay used base `446cca2663` and all 199 frozen recipes except the reserved one.

| Reader | Checks | `read` | `qualified` | `partial` |
| --- | --- | ---: | ---: | ---: |
| Base | Base | 114 | 66 | 19 |
| This change | Base | 117 | 66 | 16 |
| This change | New | 126 | 66 | 7 |

The middle row was measured before the relation list and the loft fix were added. No recipe or field got worse. Some `count` holds disappeared because the curve counts now agree.

The parsed parameters of 2920 frozen files were compared. 28 files changed, all of them curves through entered points. Each gained nine point coordinates. Nothing else changed.

## Altered bytes

One value was changed at a time in one save of each recipe:

| Value | Result |
| --- | --- |
| Entered curve coordinate (3) | Published as the changed value |
| End point of a 3D line (5) | Published as the changed value |
| Focus and end point of a parabola (3) | Published as the changed value |
| Pattern count, two copy operands, one fixed operand | Published as the changed value |
| Loft centreline owner | Published as the changed input |

A relation operand changed in a parabola save or in a 3D sketch save goes unnoticed, because relations are published only for sketches with repeated circles.

## Limits

All saves are exposed training evidence. This is not held-out validation, native acceptance, lossless conversion or writer support. Most field meanings are unknown and keep their loader offsets as names.

- Arcs and splines in a 3D sketch leave the sketch as it was
- A second loft or sweep in a file has no class name in the scan, so a tie still removes its inputs
- Only one circular pattern per sketch was measured, always with a centre point
- `surface-cut` and `split-line-projected` still lack inputs. The reader stops at `moPlanarSurface_c` and `moPLine_c`

See the gotchas on [aligned points](../../../../Gotchas/Solidworks/Archive/AlignedPointsAreNotRectangles.md), [parabolas](../../../../Gotchas/Solidworks/Archive/ParabolasLookLikeLines.md), [3D points](../../../../Gotchas/Solidworks/Archive/SpatialSketchPointsHoldThreeValues.md), [creation stamps](../../../../Gotchas/Solidworks/Archive/CreationStampsCanTie.md) and [pattern counts](../../../../Gotchas/Solidworks/Archive/PatternCountsAreDoubles.md).
