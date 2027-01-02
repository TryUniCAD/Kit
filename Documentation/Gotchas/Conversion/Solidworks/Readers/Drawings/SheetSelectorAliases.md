# Sheet selectors can have two names in the drawing dictionary

The reduced sheet controls retain one dictionary name for each property. Requiring exactly one name for every selected identifier [rejected an original drawing](https://github.com/TryUniCAD/Kit/commit/144e55be1f4af32900443a4623e100f0a7f8de79) during inventory export.

All [12 original dictionaries](../../../../../../re/solidworks/SheetInventory/SheetDictionary.json) pair each of `SW-Current Sheet`, `SW-Total Sheets` and `SW-Sheet Name` with a second spelling. For example, `SW-Sheet Name(Sheet Name)` has the same identifier as `SW-Sheet Name`. Only the short name owns the value.

Check the canonical name and identifier. Accept the exact optional parenthesized spelling with that identifier. Refuse an independent value or an unrelated dictionary name for the same identifier. The [corrected export](../../../../../../re/solidworks/SheetInventory/WindowsViewInventory.json) inspected all 12 originals. The [integration cases](../../../../../../tests/Convert/Solidworks/Drawing/IndexTests.py) cover shared and conflicting identifiers.
