# Prepare the saved candidate for a fresh reopen

Use the [writer qualification guide](../../../../Reference/Research/Writers/CodecWriterQualification.md#prepare-a-fresh-candidate-reopen-offline)
to check the four pinned phase inputs against their independently pinned observation records.
The handoff checks the source digest, phase role, and clean exit of each distinct SOLIDWORKS process.
It requires `ControlBefore`, `EditControl`, `CandidateGenerated`, and `ControlAfter` to run in that order.
Each process must exit before the next process starts.
It verifies the saved derivative against the candidate observation before publishing a reopen request without an edit.
Missing or inconsistent evidence holds the handoff and prevents publication.

See [writer observation order](../../../../Gotchas/Research/Writers/WriterReopenObservationOrder.md) for the timestamp requirement.

The published record pins the original custody record, four observations, saved derivative, and reopen request.
It remains at `awaiting_fresh_reopen` with write verification pending.
The tool performs no CAD operations.

## Verification

A Windows Python 3.14 synthetic process smoke exercised offline phase preparation and reopen handoff.
It produced two byte-identical handoffs and held 24 invalid cases, including missing or changed evidence,
changed derivative bytes, and reused process lifetimes. The input files stayed byte-identical.
The smoke blocked process launches and COM imports inside both handoff commands.
The ordering fix kept both valid handoffs byte-identical and increased the invalid cases held to 28.
The added cases covered an early after-control, overlapping phases, and an exit time equal to the next start time.
Native acceptance remains pending.
