# Identical view centres can belong to different sheets

The keyword sheet order can suggest pairing its first view with the first saved position. A coordinate lookup also seems sufficient when the views are spaced apart.

In the [original two-sheet drawings](../../../../../../re/solidworks/SheetInventory/WindowsViewPositionsClassic.json), the inventory lists Sheet2 before Sheet1. In the coincident drawing both views have the same coordinates. Sorting by sheet or indexing by centre can swap owners or discard an entire view.

Even an exact count and a valid `SW-Config-Model-View-Sheet-List` cannot establish display ownership. Exchanging two whole display pairs preserves both checks. Keep the display order separate from the [sheet inventory](../../../../../../Documentation/Changes/Solidworks/Inspection/Drawings/SolidworksViewPlacements.md) and require a matching count. Only return the owner when there is exactly one view and one position. Preserve equal coordinates. The [integration cases](../../../../../../tests/Convert/Solidworks/Drawing/Placement/ViewPairTests.py) exchange two complete display pairs under a fixed index and reverse the index with two equal centres and distinct scales. Both leave `SoleOwner` unset.
