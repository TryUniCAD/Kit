# Project points using a saved SOLIDWORKS drawing frame

Use this opt-in inspection for one positioned model view in a supported 2026 drawing. The operation reads the drawing without opening the referenced model.

```python
from pathlib import Path
from convert.adapters.solidworks.SheetInventory.Orientation.InspectRotation import InspectRotation
from interchange.geometry.Models.VectorSpace import SpaceVector

view = InspectRotation(Path("drawing.SLDDRW").read_bytes())
origin = view.Project(SpaceVector(0.0, 0.0, 0.0))
print(view.Owner.SheetName, view.Owner.View.NameValue, origin.x, origin.y)
```

`Inventory`, `Owner` and `Position` use the [saved placement](SolidworksViewPlacements.md) from the same parsed archive. `Transform` describes the matching model frame in `Contents/Definition`.

| Field | Stored meaning |
| --- | --- |
| `Offset` | Byte position of the direction within the uncompressed stream |
| `Direction` | Unit model support normal, consistent with column three |
| `Explicit` | Whether the nine rotation values are present |
| `Matrix` | Three rows in native order, identity when omitted |
| `Translation` | Model support translation in metres |
| `Factor` | Near-unit support factor, separate from the sheet and view scales |

The reader requires a [complete record](../../../../../Documentation/Gotchas/Conversion/Solidworks/Readers/Drawings/OptionalViewMatrix.md) and a proper rotation. It checks row lengths, mutual orthogonality, determinant and normal with a tolerance of 0.000001. Translation components must have magnitude below one metre. Adding the rotated model centre must leave less than a micrometre per component. Exactly one view and one matching transform must survive. Missing or ambiguous records raise `ValueError`.

`Project` subtracts the stored model centre, takes dot products with the first two matrix columns, applies the saved view scale and adds the sheet position. Both input and result are in metres. The [point transform](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/solidworks/records/DrawingScaledViewProjection2026.md#point-transform) treats scales within 1e-8 of one as unity. The original scale remains available. The [support translation](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/solidworks/records/DrawingScaledSupports2026.md#general-frame-rules-within-this-disclosed-profile) checks the frame. Adding it again would displace the projected centre.

## Limits

The stored frame can differ from what the application reconstructs from the [model view name](https://github.com/TryUniCAD/Kit/blob/354e443f662586f8104da3589f4f95f2d28275e7/Documentation/Gotchas/Conversion/Drawing/SolidworksDrawingOrientationName.md). This operation cannot verify a named orientation, associate multiple views, determine edge visibility, edit a view or qualify a drawing conversion. Use `InspectViews` when only placements are needed.

## Evidence

Windows SDK 3511374b6c2bf8af81edfa765676ae1610a10e69 recovered all six single-view #108 drawings on Python 3.13.0 and 3.14.6. Both exports agreed. Across six positions and 42 point projections per runtime, the largest absolute differences from the published rotations and derived point coordinates were 3.56e-15 and 1.67e-16 m respectively. Each inventory and placement matched #1037. Shared candidate execution is pending. No new SOLIDWORKS session, publication or native qualification.

Compare the [3.13 observations](../../../../../re/solidworks/SheetInventory/WindowsDrawingFramesClassic.json), [3.14 observations](../../../../../re/solidworks/SheetInventory/WindowsDrawingFramesModern.json) and [input provenance](../../../../../re/solidworks/SheetInventory/README.md#single-view-frames). The [four published rotations](https://github.com/TryUniCAD/Kit/blob/354e443f662586f8104da3589f4f95f2d28275e7/tests/convert/solidworks/drawing/SolidworksDrawingTests.py#L524-L550) and two authored front views supply the expected bases. The sheet coordinates are calculations from those controls. The [integration cases](../../../../../tests/Convert/Solidworks/Drawing/Orientation/ViewTurnTests.py) cover both identity encodings, a quarter turn, scale tolerance, malformed data, ambiguous records and the multiple-view refusal.

After bounding both ends of each record, Windows SDK a8c2da1eeaa83c15e5e42dc83ec113c7e76c8576 returned identical positions, transforms and 42 projected points from the same six drawings on each runtime. Four integration cases cover records crossing the descriptor or trailer. See the [definition boundaries](../../../../Gotchas/Conversion/Solidworks/Readers/Drawings/DrawingPoseBoundaries.md).
