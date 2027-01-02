# Inspect the saved note text of a SOLIDWORKS drawing

Pass immutable drawing bytes to `InspectNotes` to collect the document's saved keyword strings. Each note corresponds to a direct, plain `Note` child of the keyword root. The result retains the same [sheet inventory](SolidworksSheetInventory.md) and source digest as `InspectSheets`.

```python
from convert.adapters.solidworks.SheetInventory.InspectNotes import InspectNotes

report = InspectNotes(payload)
for index, text in enumerate(report.Notes):
    print(report.Inventory.SourceDigest, index, repr(text))
```

The tuple follows keyword order. Repetitions, parsed whitespace and empty strings survive. An absent note list yields an empty tuple. XML escaping and line endings follow XML parsing rules. An attributed, structured, nested, namespaced or differently cased note fails text inspection. Existing sheet inspection remains independent. Neither operation follows external references.

## Limits

The [keyword sequence](../../../../Gotchas/Conversion/Solidworks/Readers/Drawings/DocumentNoteOwners.md) can contain both authored captions and format text. It cannot establish an annotation count, owner, position, style, rendered text or property evaluation. An empty result only establishes the absence of these keywords. Treat all returned content as potentially private text. This reader adds no conversion or writing route.

## Evidence

Windows SDK 71afa2e53d4ca121d900f29999b779827e691a91 exported 97 ordered note strings across 12 original drawings on Python 3.13.0 and 3.14.6. Both runtimes reproduced every observed string and order from the pinned keyword exports at 3c05335716e0b3706b49766f27e41eea138ee299. Six drawings contained no note keyword. All four disclosed authored captions were present. Shared candidate execution is pending. No new SOLIDWORKS session, publication or native qualification.

The [classic report](../../../../../re/solidworks/SheetInventory/WindowsDrawingNotesClassic.json) and [modern report](../../../../../re/solidworks/SheetInventory/WindowsDrawingNotesModern.json) identify the files and streams from [the pinned corpus](../../../../../re/solidworks/SheetInventory/Origins.json). Each contains a digest per UTF-8 note in saved order and a digest of the complete inspection JSON. All 12 JSON digests matched between runtimes. The [three view examples](https://github.com/TryUniCAD/Kit/blob/354e443f662586f8104da3589f4f95f2d28275e7/re/tooling/harness/AuthorDrawings.vbs) each produced one note. The [multi-sheet example](https://github.com/TryUniCAD/Kit/blob/354e443f662586f8104da3589f4f95f2d28275e7/re/tooling/harness/AuthorMultiSheet.vbs) contained its authored note among 32 keywords.

The [SDK integration cases](../../../../../tests/Convert/Solidworks/Drawing/NoteTextTests.py) use reduced controls, explicit independent text edits and invalid owner and document contrasts. The full drawings remain disclosed regression inputs. The research pipeline has no drawing acceptance route.
