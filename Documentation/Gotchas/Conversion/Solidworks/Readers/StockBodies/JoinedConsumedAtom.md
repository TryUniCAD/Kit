# A join has a separate consumed atom

A selector for the stock body alone does not account for the consumed geometry. The [raised seed graph](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/solidworks/records/LocalLinearPatternRaisedSeed2026.md) also has an embedded f530 array on the second feature. Its single entry aliases the plate atom. The second output array names the new result. Substituting either an equivalent new atom or the active result changes the history.

Bind the original plate in both the selector and consumed array, then retire it. The fresh layout admits this conditional array for the moICE_c case with presence flag one. Preserve the separate saved-document rules. See the [emitted ownership evidence](../../../../../../re/solidworks/measurements/2026/JoinedBossModern01.json).
