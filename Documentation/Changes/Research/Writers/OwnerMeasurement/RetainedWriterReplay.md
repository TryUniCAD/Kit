# Preserve writer history through rebuilds and packing

For a six-phase handoff with decision pins, pass the same ordered intermediate files to both VerifyWriterRebuilds.py and PrepareWriterPackingEvidence.py. Repeat `--sequence-predecessor PATH` for every intermediate Decision.json, including repeated checks of the same observation prefix. Use the existing handoff and rebuild digest arguments. Both commands take the endpoint pins from the handoff. The [runner](OfflineWriterSequence.md) returns the history in order.

Rebuild verification checks history before generation and before publication. Packing compares the handoff and rebuild pins, replays both, and checks the owner evidence again before publication. A legacy handoff without decision pins uses the original invocation. See [retaining predecessor files](../../../../Gotchas/Research/Encoder/WriterReplayHistory.md).

On Windows with Python 3.14, `python -IB re/tooling/sw2026/CheckWriterPackingEvidence.py --root CHECKOUT` carried both pins through six simulated phases, owner review preparation, two rebuilds and the packing hold. Additional process checks rejected missing, reordered and changed history. Legacy replay passed. Verification remains pending. No measurement envelope, native acceptance or unseen validation was produced.
