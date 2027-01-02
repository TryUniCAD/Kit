# A drawing transform can overlap framing bytes

A complete set of finite values can still come from an incomplete record. At the start of the definition body, the last byte of the root class name can stand in for the least significant byte of a zero direction component. At the other end the trailer can begin with `af 0d 00 00 00 00 f0 3f`. Interpreted as a double this is close enough to unity to pass the factor check.

Use the [parsed root bounds](../../../../../../src/convert/adapters/solidworks/SheetInventory/CheckSheetRoot.py) for the entire record. Stop the factor search before the trailer and check each possible start against the end of the descriptor. Preserve stream-relative offsets. A record ending exactly at the trailer remains valid.

The [boundary inputs](../../../../../../tests/Convert/Solidworks/Drawing/Orientation/RotationInputs.py) exercise both overlaps with and without a matrix. [TestPoseBounds](../../../../../../tests/Convert/Solidworks/Drawing/Orientation/ViewTurnTests.py) requires a readable placement and rejected orientation for each.
