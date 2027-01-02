# Identical view centres can belong to different sheets

The keyword sheet order can suggest pairing its first view with the first saved position. A coordinate lookup also seems sufficient when the views are spaced apart.

In the [original two-sheet drawings](../../../../../../re/solidworks/SheetInventory/WindowsViewPositionsClassic.json), the inventory lists Sheet2 before Sheet1. In the coincident drawing both views have the same coordinates. Sorting by sheet or indexing by centre can swap owners or discard an entire view.

Retain the ordered sheet and view name pairs from `SW-Config-Model-View-Sheet-List`. Resolve each against the [sheet inventory](../../../../../../Documentation/Changes/Solidworks/Inspection/Drawings/SolidworksViewPlacements.md) and consume one complete display pair per entry. Preserve equal coordinates. The [integration cases](../../../../../../tests/Convert/Solidworks/Drawing/Placement/ViewPairTests.py) exchange the index order while keeping two identical centres and distinct scales.
