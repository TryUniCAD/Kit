# A ghost partition is not a saved result

`Config-0-GhostPartition` holds wire bodies of a sweep. It does not hold the solid of the part.

Its name also ends in `Partition`, so a loose name check takes it for a saved body.
The reader then stops using the typed records and guesses the geometry.

Exclude this name when you check for a saved body.
