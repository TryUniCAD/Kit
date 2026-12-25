# The first class definition depends on the seed

## Expectation

A class name that appears in the record of one recipe and not in another looks like the field that separates them.

## Actual behavior

A stream spells out a class name only once, in the first record that uses it.
Two recipes with different seed features can therefore show different names for the same content.
`moCStringHandle_c` appears in the retained spiral records and not in the helix records, which does not show that it selects a spiral.

## Workaround

Count a class as absent only when no earlier definition exists, or when its map index is known and that reference does not occur in the record.
Treat a class difference as a lead until every candidate recipe also has a save with a driving edit.
Prefer a class tag in one reader-named field, or an integer that equals an independent native readback for at least three recipes.

[Offline decision worker](../../../../Changes/Research/Working/Offline/OfflineDecisionWorker.md)
