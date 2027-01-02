# Drawing sheet indexes and extended paper rows

## Expectation

A drawing with two sheets has two keyword sheet entries in the same order as the paper rows. Each row has the same number of fields.

## Observations

In the [two-sheet control](../../../../../../re/solidworks/SheetInventory/Controls/multisheet.SLDDRW), the saved keyword sequence contains Sheet2, Sheet Format1 and Sheet1. The format entry has no paper row. The name index lists Sheet1 before Sheet2. The current sheet is Sheet2. Its paper row includes a sheet format path and two trailing fields. After removing the row terminator, the ordinary row has seven fields and the extended row has ten.

The information XML also has a value and a dictionary entry with the same name. The dictionary entry has no value child. A search by name alone yields both records.

## Handling

Join real sheets by name, skip the separate format entry, and match the dictionary identifier to the value owner. Read the dimensions and ratio from the common part of each supported row. Keep the saved sheet scale separate from view scale. Do not open the saved format path.

The [first export](https://github.com/TryUniCAD/Kit/commit/6e5ae7eba862d175fb5fb7451ff11094c352c82f) incorrectly allowed nine fields and rejected the external format. The [corrected export](../../../../../../re/solidworks/SheetInventory/WindowsInventory.json) inspected all 12 original drawings including the two multi-sheet cases. The [earlier observation](https://github.com/TryUniCAD/Kit/blob/354e443f662586f8104da3589f4f95f2d28275e7/Documentation/Gotchas/Conversion/Drawing/SolidworksSheetFormatKeyword.md) records the extra format entry.
