# A drawing note keyword has no sheet owner

In [the two-sheet drawing](../../../../../../re/solidworks/SheetInventory/WindowsDrawingNotesModern.json), the [authoring script](https://github.com/TryUniCAD/Kit/blob/354e443f662586f8104da3589f4f95f2d28275e7/re/tooling/harness/AuthorMultiSheet.vbs) inserts one note. The saved keyword stream contains 32 plain `Note` elements directly under `Keywords`, including that caption. None of the 32 supplies sheet or view identity. The same document also carries label and format text.

Keep every string, including repetitions, in encounter order. Treat them as saved document text. Do not select the first or last item as the authored note, infer a graphical owner from the surrounding sheet, or count these strings as independent editable annotations. Use the [inspection entry point](../../../../../Changes/Solidworks/Inspection/Drawings/SolidworksDrawingNotes.md) for text recovery only.
