# Inspect saved SOLIDWORKS drawing view positions

Read the placement of each indexed view in the supported 2026 drawings without opening a linked part.

```python
from pathlib import Path
from convert.adapters.solidworks.SheetInventory.Placement.InspectViews import InspectViews

report = InspectViews(Path("drawing.SLDDRW").read_bytes())
for entry in report.Views:
    position = entry.Position
    print(entry.Owner.SheetName, entry.Owner.View.NameValue,
          position.CenterX, position.CenterY, position.Scale)
```

`Inventory` retains the [sheet inventory](SolidworksSheetInventory.md) including sheet scales. Each `Owner` carries a sheet ID, sheet name and the original model view. Entries follow the saved configuration index. [Two sheets can share a view centre](../../../../../Documentation/Gotchas/Conversion/Solidworks/Readers/Drawings/RepeatedViewCentres.md).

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

Windows SDK 87315d9b774a42df86f11c7cf9c1237a66d06224 read 12 #108 drawings on Python 3.13.0 and 3.14.6. All 21 positions matched the published coordinates by sheet and view on both runtimes, including the coincident pair. The scale3 view retained scale 3 on a scale 2 sheet. All 12 inventories matched #1019 and both exports agreed. Shared queue execution pending. No new SOLIDWORKS session, publication or native qualification.

Compare the [3.13 observations](../../../../../re/solidworks/SheetInventory/WindowsViewPositionsClassic.json) and [3.14 observations](../../../../../re/solidworks/SheetInventory/WindowsViewPositionsModern.json) against the [published placements](https://github.com/TryUniCAD/Kit/blob/354e443f662586f8104da3589f4f95f2d28275e7/tests/convert/solidworks/drawing/SolidworksDrawingTests.py#L190-L236), [orientation controls](https://github.com/TryUniCAD/Kit/blob/354e443f662586f8104da3589f4f95f2d28275e7/re/tooling/harness/AuthorOrient.vbs) and [scale control](https://github.com/TryUniCAD/Kit/blob/354e443f662586f8104da3589f4f95f2d28275e7/re/tooling/harness/AuthorScale.vbs). The [corpus record](../../../../../re/solidworks/SheetInventory/README.md#saved-display-pairs) documents input hashes and comparison limits. The [integration cases](../../../../../tests/Convert/Solidworks/Drawing/Placement/ViewPairTests.py) exercise order, equal centres, bounds, disagreement, missing data and extra records through drawing archives.
