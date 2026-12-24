# Saved SOLIDWORKS revolve sketch length precision

The public reader now restores a rounded metric sketch length from its own
resolved feature record when the record has a unique named metre scalar and
two saved local point handles. The scalar must agree with the distance between
the saved points and with the configured display precision. The sketch keeps
its public parameter owner and its original display text. Existing inch
binding continues to use the established inch reader.

The reader preserves the prior result when a handle is unsupported or the
display or saved geometry disagrees. This change covers sketch length
precision. It leaves revolve feature direction, operation ownership and
conversion acceptance open.

Verification used seven receipt-pinned cut revolve archives and seven
independently authored thin revolve archives, including control saves,
dimension edits and inch copies. The same strict SDK comparisons against
fresh SOLIDWORKS reopens passed 70 of 70 after the change and 44 of 70 before
it. The existing P05 fixture also passed four public archive tests, including
disagreements in the scalar, point handle and display. No new CAD archives
or vendor software are included in this change.
[Native readback](../../../../../../re/solidworks/records/RevolveSketchPrecision/NativeReadback.json)
· [Verifier](../../../../../../re/solidworks/records/RevolveSketchPrecision/Verify.py)

The `A04c` decoder follow-up is In Progress on the cut revolve project item
`PVTI_lADOFJcHKs4BtfoKzhMcXx4`. Stephen316 / Codex owns this scope on
`codex/revolve-sketch-length-readback`. It depends on the cut and thin native
reopen receipts and the saved sketch grammar. Exit requires the measured
length comparisons, refusal controls, current CI and configured approval.
