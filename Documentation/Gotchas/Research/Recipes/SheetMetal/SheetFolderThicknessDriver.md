# Sheet thickness can be driven by the sheet metal folder

The driving `Thickness` dimension can belong to the sheet metal folder feature instead of the `SheetMetal` or base feature. A lofted bend part is one example. Searching only the feature that made the body finds no driver. Search the folder as well, then check the body volume after the edit. This was observed in SOLIDWORKS 34.4.1. Also see [the base flange case](../SheetThicknessWritebackOwner.md).
