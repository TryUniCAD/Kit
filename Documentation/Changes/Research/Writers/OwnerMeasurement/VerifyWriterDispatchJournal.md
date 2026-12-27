# Offline dispatch journal verification

Use the [journal preflight option](WriterJournalPreflight.md) to compare the journal with the history retained by both builds.

Use this read-only command to check a completed [dispatch journal](WriterDispatchJournal.md) from `run_sequence(..., journal=True)`. The command checks the 13 expected event files and replays all eight decision files against independently retained root and final digests. It binds each dispatch to the retained decision that enabled it, the decision that accepted it, and the request, observation, log and custody of the same worker. Every worker interval must fall inside its dispatch interval, and the six dispatches must be ordered.

The six roles are `ControlBefore`, `EditControl`, `CandidateGenerated`, `ControlAfter`, `CandidateReopen` and `FinalControl`. The accepting decision for `ControlAfter` records that reopen preparation is required. The next decision enables `CandidateReopen`. The final control repeats the `ControlAfter` request in its own worker directory and time interval.

## Use

Retain the SHA-256 digests of the terminal journal record and the first and last decisions separately from the evidence directory. Keep the completed attempt at its original absolute paths, including the `Decision00` through `Decision07` directories and the six worker directories. Present the retained hashes to the command using Windows Python 3.14.

```powershell
python -B re/tooling/sw2026/VerifyWriterDispatchJournal.py --journal 'C:/path/to/attempt/DispatchJournal/SequenceCompleted.json' --journal-sha256 TERMINAL_SHA256 --sequence-root-sha256 ROOT_SHA256 --sequence-sha256 FINAL_SHA256
```

Success returns JSON with `status: dispatch_journal_verified`, `write_verification: pending` and `capture_authorized: false`. Inconsistent or incomplete evidence exits with status 1. The check relies on the provenance of the separately retained digests and a stable evidence directory. It checks recorded process times and file custody. Native measurement, authenticity of the underlying observations and owner attestation require separate evidence.

## Synthetic process smoke

Run `python -B re/tooling/sw2026/CheckWriterDispatchJournal.py` from the repository root to exercise the producer, replay the journal and reject an altered event. The separate extended exercise used a synthetic packing fixture and ran the verifier as a subprocess.

The Windows Python 3.14.6 run exited 0. It verified all six roles, eight decisions and thirteen journal events, rejected 22 invalid cases, and replayed the restored original journal. The rejection cases covered bad independent digests, missing and extra events, mixed attempt IDs, wrong decision and request bindings, dispatch and worker timing, modified observation/custody/log files, reordered pins, truncated JSON, an interrupted producer and a complete journal from another attempt. The run used synthetic fixtures throughout.
