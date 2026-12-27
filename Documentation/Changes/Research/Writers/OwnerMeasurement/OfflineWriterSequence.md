# Run the six writer observations offline

On Windows with Python 3.14, import `run_sequence` from `re/tooling/sw2026/RunWriterSequence.py` with that directory on the import path. Supply the phase directory, independently retained phase digest, unused output directory and a trusted offline adapter.

The runner calls `execute(role, request, target)` once per phase. The target is a new directory. The adapter supplies the observation and worker files there and returns the absolute Record.json path and its digest. The runner checks worker times against the call interval, verifies the retained decisions and custody, and prepares the reopen request after the intermediate control. Exceptions halt the sequence. Preserve the interrupted directory for investigation.

A successful return includes eight ordered decision pins, six observations and the reopen input pin. Retain the first and last digests independently and supply all six intermediate paths in order for [handoff verification](WriterDecisionHistoryVerification.md). The final control repeats the original control request after the reopen. Capture remains unauthorized and verification stays pending.

Use a trusted adapter and stable clock. These checks cannot authenticate an adapter that fabricates timestamps or measurements. The owner must manage exclusive dispatch across output directories. See [interrupted attempts](../../../../Gotchas/Research/Encoder/InterruptedWriterSequence.md).

## Process evidence

Run `python -IB re/tooling/sw2026/CheckWriterPackingEvidence.py --root CHECKOUT`. The Windows synthetic process exercise completed all six roles, checked eight decision hashes, rejected missing custody and copied stale timestamps, propagated interruption and refused reuse of both interrupted and completed directories. Separate handoff checks refused reordered predecessors. Legacy packing stayed held with no measurement envelope. No native application ran.

Retain all decisions for [rebuild and packing replay](RetainedWriterReplay.md).
