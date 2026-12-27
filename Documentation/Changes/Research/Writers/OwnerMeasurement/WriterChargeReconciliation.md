# Reconcile six writer charges with one journal

Use the [owner expectations](WriterOwnerExpectations.md) contract where the phase-input SHA-256 is the plan identity. Preserve the runner's terminal dispatch journal digest separately. After all charges have settled, close the owner ledger and retain a trusted standalone snapshot and digest outside the output tree. Keep the sequence at its original absolute path and both inputs quiescent.

```powershell
python -I -B re/tooling/sw2026/ReconcileWriterCharges.py --output $SequenceDirectory --ledger $LedgerSnapshot --phase-inputs $AbsolutePhaseInputPath --plan-sha256 $PhaseInputDigest --ledger-sha256 $SnapshotDigest --terminal-sha256 $JournalDigest
```

The command requires SQLite deserialization and a delete-journal snapshot without companion files. Exit 0 prints a private JSON report. Exit 2 reports a refusal. The reader matches six returned charges from one owner session to thirteen events from one attempt. Supply the original absolute phase-input path independently. The command checks its path, length and contents against the pinned decision and rereads the file before returning. It checks the selector decisions, worker requests, logs, records and custody pins. The sixth journal role uses the existing control-after worker request.

A match establishes accounting consistency only. The audit cannot detect transient changes that revert between reads or verify original native execution. It leaves capture unauthorized and write verification pending.

A Windows synthetic exercise ran 27 scenarios including mixed attempts, incomplete charges, mismatched decisions, altered logs and an interrupted worker. A second exercise used synthetic subprocess observations and confirmed that replacing the plan in a copied ledger failed even with a matching file digest.
