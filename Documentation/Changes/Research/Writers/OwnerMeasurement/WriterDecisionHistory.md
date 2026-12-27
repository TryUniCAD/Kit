# Retain a writer decision between observations

Use the [offline selector](WriterObservationSequence.md) with an unused private directory for each decision. Start with zero records.

```powershell
python -IB re/tooling/sw2026/SelectWriterPhase.py --phase-inputs PHASE_DIRECTORY --phase-sha256 PHASE_PIN --sequence-output STEP_ZERO
```

Save the returned `sequence_decision.sha256` independently. On the next call, supply the same phase inputs, the complete observation prefix and the previous decision.

```powershell
python -IB re/tooling/sw2026/SelectWriterPhase.py --phase-inputs PHASE_DIRECTORY --phase-sha256 PHASE_PIN --record ControlBefore RECORD_PATH RECORD_PIN --prior-decision STEP_ZERO/Decision.json --prior-sha256 PRIOR_PIN --sequence-output STEP_ONE
```

Advance by one requested observation or recheck the same prefix. When the fourth observation returns `prepare_reopen_input`, prepare the reopen request and submit the same four records with its path and digest before advancing. Retain the newest digest after every call.

The selector checks the previous requests, records and worker custody against the independently pinned decision. It repeats selection before exclusive publication. The owner must serialize calls and retain the current digest. Independent output directories can contain competing histories. A stale digest, legacy invocation without these options or a downstream tool that skips the check cannot establish freshness. No decision authorizes capture or establishes write verification.

Use the [anchored history check](WriterDecisionHistoryVerification.md) when handing the final decision to the owner.

## Process check

Run `python -IB re/tooling/sw2026/CheckWriterPackingEvidence.py --root CHECKOUT` with Python 3.14. The synthetic exercise advanced through all six roles, checked the terminal decision and refused a skipped prefix. It used no native application.
The legacy selection accepted a replacement log with matching replacement custody. The pinned sequence refused that change. Packing stayed held and no measurement envelope was emitted.

The six-observation handoff also checks [intermediate control order](../../../../Gotchas/Research/Encoder/IntermediateWriterControl.md) before either rebuild. A synthetic swapped pair was refused at handoff.
