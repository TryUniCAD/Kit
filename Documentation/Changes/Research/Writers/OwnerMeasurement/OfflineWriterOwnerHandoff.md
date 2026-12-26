# Compare pinned owner observations after the fresh reopen

Use the [writer qualification guide](../../../../Reference/Research/Writers/CodecWriterQualification.md#compare-the-five-owner-observations-offline)
to compare five SOLIDWORKS observation records after a fresh candidate reopen.
Supply the pinned reopen handoff, the separately pinned reopen record, and the original independent expectations.
The command rechecks the saved derivative and compares the recorded states with the authored line loop and independent controls.
It requires five distinct owned processes with normal exits and the same recorded build identity.

`OwnerHandoff.json` records the evidence pins, comparison counts, and whether the trailing control followed the reopen.
Write verification stays pending for owner review.
The handoff covers the forward blind boss comparison contract and runs offline on saved files.
See the [round-trip packer input note](../../../../Gotchas/Research/Writers/RoundTripPackerRequiresMeasureRun.md) for the full packer's input requirements.

## Verification

A Windows Python 3.14 command-line smoke used synthetic byte markers and observation records.
Two runs produced byte-identical handoffs, each with five observations and eleven compared states.
The smoke checked both trailing-control orders and verified that write verification stayed pending.
Nine cases held publication, including changed pins, reused or overlapping lifetimes, and measurement differences.
The smoke blocked process launches, network calls, and COM imports inside the offline commands.
Native acceptance remains pending.

Each recorded exit must precede the next start strictly. ControlBefore must
finish before EditControl starts. An additional Windows process smoke held
a reopen starting exactly at the preceding exit. In the four-request
workflow ControlAfter already finished before the reopen request was issued,
so the five observations alone cannot demonstrate a control after that reopen.
