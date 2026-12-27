# Select the next writer observation offline

Run the selector from a trusted Windows checkout with the pinned measurement
bundle, independent expectations, original and edited controls, and executable
available at their recorded paths.

```powershell
python -IB re/tooling/sw2026/SelectWriterPhase.py --phase-inputs PHASE_DIRECTORY --phase-sha256 PHASE_INPUTS_SHA256
```

Append one `--record ROLE RECORD_PATH RECORD_SHA256` for each completed
phase in order. Supply the entire history from independent owner records.
The selector cannot discover omitted work. It regenerates the phase inputs
in temporary storage and checks the supplied observations, process order
and worker files. Keep the output private because it contains request paths.

For decisions retained between calls, [pin the observation history](WriterDecisionHistory.md) before the first observation. Keep each digest outside the observation directory.

1. Supply `ControlBefore`, `EditControl`, `CandidateGenerated` and `ControlAfter`.
2. At `prepare_reopen_input`, use `PrepareWriterReopenInput.py`. Include
   `--reopen-input DIRECTORY --reopen-sha256 REOPEN_INPUT_SHA256` on subsequent calls.
3. Supply `CandidateReopen` and then `FinalControl`. The latter repeats the
   original ControlAfter request in a distinct process after the reopen.
4. Send the six records to `PrepareWriterOwnerHandoff.py` for comparison.

A ready phase is advisory. The selector does not lock inputs, reserve work,
launch the native application or grant permission. The owner must check
fresh inputs, allowances, stop state and duplicate protection before launch.
A refusal exits 1. Six observations leave verification pending.

The Windows process smoke in `CheckWriterPackingEvidence.py --root CHECKOUT`
exercised each transition and the separate reopen preparation step using
synthetic observations. It rejected a skipped phase, changed control,
altered request and changed worker log. It supplies no native acceptance.
