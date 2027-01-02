# A saved drawing can have an empty property view

In the two-sheet controls, the keyword list starts with Sheet2. Its `CustomPropertyView` element contains no text, even though its view has a model and a configuration. Sheet1 stores `Default`. The [original document export](../../../../../../re/solidworks/SheetInventory/WindowsSheetPropertiesModern.json) records three empty captions across 14 sheets. The [reduced controls](../../../../../../re/solidworks/SheetInventory/README.md) omit the entire element.

Return an empty string for a present empty value and `None` for omission. Do not copy a configuration name, a caption from a different sheet or the current application preference into either field. The [stored property observations](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/solidworks/records/DrawingSpatialTextConstruction2026.md#L53-L57) describe why a live property view may differ.
