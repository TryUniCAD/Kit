# Planning history can prevent generated review coverage

The [reviewer compatibility job](https://github.com/TryUniCAD/Kit/actions/runs/51671568921/job/159725085874) reported incomplete input after a new planning claim.
The planning views still regenerated correctly. The previous register had reached 161,141 bytes, beyond the offline reader's 160,000-byte limit for a single snapshot.
The reader omitted the register, so the generator could no longer prove that every changed input was supplied.

Follow the [canonical task claim procedure](../../../Changes/Planning/CanonicalTaskClaimInputs.md).
Keep live claims and exit conditions in the register and link past observations through `Details` using stable task IDs.
Verify that recombining the records recovers the original data. Regenerate the views and run the [compatibility scenario](../../../../tests/Policy/GeneratedCoverage/GeneratedBudgetTests.py) on the committed revision.
The scenario reads both Git revisions, so working tree changes alone cannot repair an oversized starting snapshot.
