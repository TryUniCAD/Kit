# Verify saved SOLIDWORKS drawing references

## Usage

Pass the original drawing bytes to [InspectLinks](../../../../../src/convert/adapters/solidworks/SheetInventory/InspectLinks.py). Use `Parts` to find every sheet and view that refers to a particular part before relocating a drawing.

```python
from convert.adapters.solidworks.SheetInventory.InspectLinks import InspectLinks

links = InspectLinks(payload)
for part in links.Parts:
    for owner in part.Views:
        view = owner.View
        print(part.PathValue, owner.SheetName, view.NameValue, view.Description, view.ConfigId)
```

The result keeps the [sheet inventory](SolidworksSheetInventory.md) in `Inventory`. Each sheet now includes `FormatPath`, the exact external format reference in the extended paper row, or `None` if no reference was saved there. This is additive for callers serializing the frozen records. An absent path says nothing about embedded format content. Neither inspection entry point opens a saved path. Treat the values as untrusted text that can include private directory names.

## How links are checked

The optional check parses the same bytes once. It requires a named kind 4 drawing owner and a nonempty external object list in `Header2`. Every entry must be an unconfigured kind 2 part whose saved name matches the stem. A model has one directory entry and can have many indexed views, each with its own sheet ID, name and configuration. The directory orders the parts. Sheet and keyword order determine the view order within each part.

The checker compares absolute drive paths using Windows separators and ASCII case equivalence. Non-ASCII characters must match exactly. It rejects ambiguous, duplicate, unlisted and unused references. A short file name alone cannot identify a model. See [directory ownership](../../../../Gotchas/Conversion/Solidworks/Readers/Drawings/DrawingDirectoryOwners.md).

## Evidence

Windows Python 3.14.6 at [`5daa38dafef2db5975abb448950b6022fb716590`](https://github.com/TryUniCAD/Kit/commit/5daa38dafef2db5975abb448950b6022fb716590) exported the [link inventory](../../../../../re/solidworks/SheetInventory/WindowsDrawingLinks.json) for all 12 [pinned originals](../../../../../re/solidworks/SheetInventory/Origins.json). The [directory observations](../../../../../re/solidworks/SheetInventory/SavedDirectories.json) at `30689962a87e804d6711ce49355c6bb71d547fde` independently bind each header digest to its source. All 21 views on 14 sheets matched their saved parts. Three sheets carried external format paths. Removing only `FormatPath` reproduced all 12 [prior inventory digests](../../../../../re/solidworks/SheetInventory/WindowsViewInventory.json).

Every original had one part. [Shared integration cases](../../../../../tests/Convert/Solidworks/Drawing/LinkTests.py) combine the reduced controls with synthetic directories for two same-named parts in different folders and for damaged links. [Format cases](../../../../../tests/Convert/Solidworks/Drawing/FormatTests.py) vary the extended paper row. Candidate execution is separate from the Windows export.

## Limits

This entry point covers the existing drawing inventory profile at version 19000 with external part references. Missing directories, empty drawings, assembly links, UNC paths and relative paths are outside this check. Use `InspectSheets` for the metadata-only path. The result establishes no file availability, referenced configuration existence, view geometry, drawing conversion or SOLIDWORKS acceptance.
