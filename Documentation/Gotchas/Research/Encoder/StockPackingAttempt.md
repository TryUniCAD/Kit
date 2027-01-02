# Equal comparison counts can hide different attempts

The portable and stock rehearsals each reported 278 numeric comparisons.
The portable attempt `0202ae0d` used an observer subset. Stock attempt
`a8625664` bound the full observer and a different session and ledger.
The stock checker refused the earlier packet even with its correct digest.

Start from the independently pinned stock inventory and frozen session.
Use a separate adapter bound to the full helper inventory before replay.
Keep both original attempts intact. Retain FinalControl as a separate
charge even though its raw request repeats ControlAfter. See the
[matching process run](../../../Changes/Research/Writers/StockPacking.md).
