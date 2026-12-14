# Decoder operations consolidation

This delivery combines the worker ceilings from [PR #552](https://github.com/TryUniCAD/Kit/pull/552), independent decoder execution from [PR #553](https://github.com/TryUniCAD/Kit/pull/553), and resident claim recovery from [PR #575](https://github.com/TryUniCAD/Kit/pull/575).
The original commits and evidence remain in the history.

Omitted worker settings use the supported ceilings, while explicit settings and resource admission remain authoritative.
Multi-worker catalogue runs use independent supervised decoders; explicit single-worker runs use the resident reader.
When a resident claim is cancelled, the reader is replaced before the next live claim without accepting stale output.
Saved configurations retain their recorded settings.

The combined claim process probe passed on Windows with Python 3.14.6 after the fixture was explicitly kept in resident mode.
The original [parallel workload receipt](../../../../../re/automation/Acceptance/ParallelDecoderDefault/Workload.json) and [claim recovery evidence](../../../../../re/automation/Acceptance/ReaderClaimRecovery/ProcessEvidence.json) apply to their recorded source revisions, not automatically to this combined revision.
Current-head CI, configured review and merge-group acceptance remain required.
The missed heartbeat, broader semantic qualification and native CAD acceptance remain open.
