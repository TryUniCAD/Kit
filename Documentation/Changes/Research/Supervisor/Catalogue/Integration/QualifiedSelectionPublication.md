# Recheck automatic field selection and publish against stable evidence

Automatic selection checks the complete qualified roster again after training shape comparison. A change to a competing slot can invalidate the original route even if the chosen slot still qualifies.

The QualifiedRead command now requires a writable exposure database and an unused output path on a filesystem that supports hard links. Input arguments remain unchanged. The command keeps its original connection open, stages the report, and rechecks the validation and source digests. It holds a short SQLite writer reservation while checking the data version and publishing the closed report. No ledger rows are changed. FieldBatch shares the destination and publication checks.

An unrelated database commit during a single read can conservatively block publication. Keep the underlying files stable and start a fresh read against current evidence after a hold. SQLite does not guard external file replacement. A published report cannot establish eligibility after later withdrawals.

## Evidence

Sixteen synthetic selector cases passed with the real qualification gate and a second SQLite connection. They included withdrawal of a nonmatching rule and its training exposure during selection. Eighteen synthetic field batch scenarios passed after extracting the publication helper. These process exercises used synthetic shapes and evidence. They establish neither unseen validation nor original-part closure.

See [withdrawn selection](../../../../../Gotchas/Research/Workers/FieldReplay/WithdrawnSelection.md) and [batch publication](SealedFieldBatchReplay.md).

A Windows process replay of QualifiedRead.Main with synthetic evidence published the explicit and automatic controls. It refused withdrawal after projection and after source confirmation, and refused all three SQLite companion destinations.
