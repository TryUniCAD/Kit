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

## Accepted offline delivery

[Scoped approval](https://github.com/TryUniCAD/Kit/pull/1019#pullrequestreview-6587628888) covered excerpts at `b070a1ea0f7afe663622d3099388f3617ad52d6b`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53238341191) passed at `35161155c67c413517117b371234fea93d06a098`. The accepted [main revision](https://github.com/TryUniCAD/Kit/commit/35161155c67c413517117b371234fea93d06a098) is `35161155c67c413517117b371234fea93d06a098`.

Matched saved external part paths across 12 drawings and 21 views. Three external sheet format references. All 79 drawing cases passed on the Linux candidate, including two synthetic same-name parts in different folders. No drawing conversion or new native acceptance.

Linux call records for this scope (79 passed) · [TestReport-1](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18441162333) · [TestReport-2](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18441782140) · [TestReport-3](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18441881928) · [TestReport-8](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18440269430) · [TestReport-9](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18441144614) · [TestReport-10](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18441282394) · [TestReport-11](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18441735798) · [TestReport-12](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18440149761) · [TestReport-14](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18440738512) · [TestReport-15](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18441517669) · [TestReport-17](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18441782015) · [TestReport-18](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18441805791) · [TestReport-21](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18440214582) · [TestReport-22](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18441262595) · [TestReport-23](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18440954843) · [TestReport-24](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18441476474) · [TestReport-25](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18441451596) · [TestReport-26](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18441571603) · [TestReport-27](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18440504619) · [TestReport-28](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18441054924) · [TestReport-29](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18440219703) · [TestReport-31](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18441765748) · [TestReport-32](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18442215252) · [TestReport-33](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18441458143) · [TestReport-35](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18440798289) · [TestReport-36](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18441672437) · [TestReport-37](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18440993125) · [TestReport-38](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18440404813) · [TestReport-40](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18442055111) · [TestReport-41](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18441451515) · [TestReport-42](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18440309422) · [TestReport-44](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18441412993) · [TestReport-45](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18440454008) · [TestReport-46](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18442235152) · [TestReport-47](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18441501260) · [TestReport-48](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18440913146) · [TestReport-49](https://github.com/TryUniCAD/Kit/actions/runs/53238341191/artifacts/18441556341)
