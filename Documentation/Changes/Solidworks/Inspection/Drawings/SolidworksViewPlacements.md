# Inspect saved SOLIDWORKS drawing view positions

Read the stored pairs of view centres and scales in the supported 2026 drawings without opening a linked part.

```python
from pathlib import Path
from convert.adapters.solidworks.SheetInventory.Placement.InspectViews import InspectViews

report = InspectViews(Path("drawing.SLDDRW").read_bytes())
if report.SoleOwner is not None:
    print(report.SoleOwner.SheetName, report.SoleOwner.View.NameValue)
for position in report.Positions:
    print(position.Offset, position.CenterX, position.CenterY, position.Scale)
```

`Inventory` retains the [sheet inventory](SolidworksSheetInventory.md) including sheet scales. `Positions` follows the display stream. Only a sole view and a sole position produce a `SoleOwner` with sheet ID, name and model view. Otherwise this field is `None`. Never pair the positions with sheets or the model index by order. [Two sheets can share a view centre](../../../../../Documentation/Gotchas/Conversion/Solidworks/Readers/Drawings/RepeatedViewCentres.md).

| Position | Meaning |
| --- | --- |
| `Offset` | Zero-based byte offset of the primary position in the uncompressed `Contents/DisplayLists` stream |
| `CenterX`, `CenterY` | Saved sheet coordinates in metres, including positions outside the paper |
| `Scale` | Dimensionless view scale stored with the repeated centre |
| `LowerX`, `LowerY`, `UpperX`, `UpperY` | Stored sheet outline in metres |
| `ModelCenter`, `ModelMinimum`, `ModelMaximum` | Stored three-dimensional model values in metres, in the model frame |

The primary unit marker at byte 24 locates a candidate. The repeated planar centre starts at byte 384. Each X and Y must have magnitude below one million metres and agree to within one nanometre per coordinate. Both Z coordinates must be zero. Scale must be at least 0.01 and below 1000. The ordered outline at byte 37 and the centre, maximum and minimum vectors at byte 135 must be finite and consistent. These are limits of the [observed layout](https://github.com/TryUniCAD/Kit/blob/354e443f662586f8104da3589f4f95f2d28275e7/src/convert/adapters/solidworks/drawing/Positions.py).

Missing, extra, overlapping or unmatched positions raise `ValueError`. A missing display stream is acceptable for an empty index. Use `InspectSheets` for metadata alone. A cached scale alone cannot distinguish [explicit, parent and sheet scale settings](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/solidworks/records/DrawingScaledViewProjection2026.md). These observations establish no orientation, current rendering, annotation placement, editing, conversion or publication support.

## Evidence

Windows SDK 4ad214c2075e91fea1498d2dde63824a95f99583 read 12 original #108 drawings on Python 3.13.0 and 3.14.6. All 21 centres matched the published coordinates per drawing, counting repeats. Six single-view drawings returned the sole owner. The other six retained all 15 positions without assigning owners. The scale3 view kept scale 3 on a scale 2 sheet. Both exports agreed and all inventories matched #1019. No new SOLIDWORKS session, publication or native qualification.

Compare the [3.13 observations](../../../../../re/solidworks/SheetInventory/WindowsViewPositionsClassic.json) and [3.14 observations](../../../../../re/solidworks/SheetInventory/WindowsViewPositionsModern.json) against the [published placements](https://github.com/TryUniCAD/Kit/blob/354e443f662586f8104da3589f4f95f2d28275e7/tests/convert/solidworks/drawing/SolidworksDrawingTests.py#L190-L236), [orientation controls](https://github.com/TryUniCAD/Kit/blob/354e443f662586f8104da3589f4f95f2d28275e7/re/tooling/harness/AuthorOrient.vbs) and [scale control](https://github.com/TryUniCAD/Kit/blob/354e443f662586f8104da3589f4f95f2d28275e7/re/tooling/harness/AuthorScale.vbs). The [corpus record](../../../../../re/solidworks/SheetInventory/README.md#saved-display-pairs) documents input hashes and comparison limits. The [integration cases](../../../../../tests/Convert/Solidworks/Drawing/Placement/ViewPairTests.py) exercise swapped complete records, independent index order, equal centres, bounds, disagreement, missing data and extra records through drawing archives.

On [candidate `1ed2d1b8918d20620e4ef417f2cfeb51fc5f7ac9`](https://github.com/TryUniCAD/Kit/actions/runs/53278845398), all 20 placement cases passed on Linux and all 20 passed in [file compatibility](https://github.com/TryUniCAD/Kit/actions/runs/53278845474). The queue timed out while the [board script scan](https://github.com/TryUniCAD/Kit/actions/runs/53278845398/job/164996672419) was still running. This candidate did not merge. No SOLIDWORKS session ran. The next attempt integrates [#987](https://github.com/TryUniCAD/Kit/commit/fc668f118709c5cbc473e6dee50c85402712d09d) with the same placement implementation.
