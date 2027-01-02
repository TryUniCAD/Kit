# A saved drawing frame can end without a rotation matrix

The [earlier scanner](https://github.com/TryUniCAD/Kit/blob/354e443f662586f8104da3589f4f95f2d28275e7/src/convert/adapters/solidworks/drawing/Orientations.py) reserved the full 129 bytes before considering a record. This misses an identity frame near the end of the stream. Its flag is zero and the nine matrix values are absent. Only 57 bytes are needed. The [front control](https://github.com/TryUniCAD/Kit/blob/354e443f662586f8104da3589f4f95f2d28275e7/re/solidworks/records/RecentOracleRuns.md#L187-L207) uses that short form.

Locate the trailing factor and check the flag at the offset for each length. Require a finite factor within 1e-9 of unity. A check for an absolute difference greater than a threshold alone can let a NaN through. Validate the [rotation, direction and translation](../../../../../../Documentation/Changes/Solidworks/Inspection/Drawings/SolidworksDrawingFrames.md) and reject multiple matches.

The [integration inputs](../../../../../../tests/Convert/Solidworks/Drawing/Orientation/RotationInputs.py) place a complete short frame immediately before the drawing trailer. The [contrasts](../../../../../../tests/Convert/Solidworks/Drawing/Orientation/ViewTurnTests.py) include a negative unit normal, a reflected basis, a nonfinite factor and duplicate records.
