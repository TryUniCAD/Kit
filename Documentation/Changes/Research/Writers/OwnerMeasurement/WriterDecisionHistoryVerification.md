# Verify writer decision history at the owner handoff

The offline owner handoff accepts an optional writer sequence proof.
Supply the independently retained zero-observation and final decision paths and SHA-256 digests.
Use all five options together with the existing six observation inputs.

| Argument | Input |
| --- | --- |
| `--sequence-root-decision` | The initial `Decision.json` |
| `--sequence-root-sha256` | The independently retained initial digest |
| `--sequence-predecessor` | Each intermediate `Decision.json`, in chronological order. Repeat the argument for each file. |
| `--sequence-decision` | The final `Decision.json` |
| `--sequence-sha256` | The independently retained final digest |

Supply all intermediate decisions, including decisions that recheck an existing observation prefix.
The history accepts seven to 32 decisions, including the root and final decision.
The handoff checks predecessor paths against the supplied list before reading the files.
It checks each link's digest and byte count, phase custody, observation prefix, and next request.
It accepts one permitted observation at a time and the separate reopen preparation step.
The handoff verifies the history again before publication and includes both endpoint pins.

Keep the decision files private and serialize their publication.
Retain the two endpoint digests outside the supplied history.
The handoff stays pending for owner review and does not authorize capture.
The legacy invocation omits these options. Keep the ordered list of intermediate paths separately for later replay. The handoff does not prevent independent histories from being created.

## Verification

Run `python -IB re/tooling/sw2026/CheckWriterPackingEvidence.py --root CHECKOUT` with Python 3.14 on Windows to exercise the ordered and reordered histories and the legacy packing path.

The offline Windows smoke used synthetic observations to verify an anchored six-observation handoff.
It exercised valid rechecks and separate reopen preparation.
It rejected altered predecessors, changed custody, skipped observations, and mismatched endpoint pins.
The smoke did not run SOLIDWORKS or establish CAD acceptance.

## Related information

- [Retain a writer decision between observations](WriterDecisionHistory.md)
- [Keep both decision pins for handoff verification](../../../../Gotchas/Research/Encoder/FinalWriterDecisionNeedsAnchoredHistory.md)

The [offline sequence runner](OfflineWriterSequence.md) returns the ordered decision pins for this handoff.
