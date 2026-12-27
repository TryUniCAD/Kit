# Offline six-phase writer attestation preflight

Run the preflight against the pinned `PackingEvidence.json` produced by
[packing preparation](WriterPackingEvidence.md). Keep the original retained
files at their pinned Windows paths. Take the packing digest and both
decision digests from the independently retained record.

```powershell
python -IB re/tooling/sw2026/CheckWriterAttestationPrerequisites.py `
  --packing C:/Evidence/Packed/PackingEvidence.json `
  --packing-sha256 PACKING_SHA256 `
  --sequence-root-sha256 ROOT_SHA256 --sequence-sha256 FINAL_SHA256 `
  --sequence-predecessor C:/Evidence/Sequence/Decision01/Decision.json
```

Repeat `--sequence-predecessor` for every intermediate decision in order.
Include the decision to prepare the reopen input and its successor. Replay binds
the logical `FinalControl` to the repeated `ControlAfter` request after the
fresh reopen. When digests or history are unavailable, the report identifies
the missing inputs. It checks both available endpoints against the phase inputs and observation prefixes even without intermediate history. The report preserves the original packing holds in `packing_holds`. A supplied inconsistent pin, record or history exits 1.

The command replays phase requests, worker custody, the original and edited
control comparisons, and the saved edit and reopen comparisons. It checks both
retained archives and manifests against the preparation pins. The report
includes the six-phase order, numeric checks by state and outstanding
prerequisites. Exit 0 means the diagnostic completed and the write verification
remains pending.

Independent native capture and dispatch evidence, a six-phase attestation
route and owner review remain prerequisites. The preflight uses standard output
and invokes no native observer or rebuild process.

## Verification

Run the existing process exercise with
`python -IB re/tooling/sw2026/CheckWriterPackingEvidence.py --root .`.
It uses synthetic observations and checks the preflight against packing output
from the owner pipeline. The preflight subprocess runs with a guard against
writes, process launches, network calls and COM imports.

On Windows with Python 3.14.6, the completed exercise replayed six roles,
eight decisions, two retained builds and 278 numeric checks. It rejected
changed packing pins, order, numeric counts, final-control role, worker log,
build manifest and decision history. Both anchored and unanchored packing
evidence stayed pending. The exercise found zero measurement envelopes.

A separate nine-case process smoke checked valid endpoints with absent
history and refused seven malformed endpoint variants. Full-history replay
remains necessary for a complete sequence check.
