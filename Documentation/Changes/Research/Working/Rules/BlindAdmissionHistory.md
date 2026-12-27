# Check validation history before blind submission

Use the [preflight command](BlindRuleSubmission.md#check-a-verifier-backed-evaluation)
with the existing exposure database controlled by the validation owner.
Supply the database path independently of the verifier report. Keep the
database and its parent directory under exclusive owner control.

Preflight checks the exact report seal, frozen training inventory and
completion of every comparison in the selected slot. It checks the current
owner of each case, source receipt, checkpoint and archive hash identified
by the report. It does not reconstruct the resolved streams or edited
control tokens. The owner remains responsible for complete exposure history,
the freshness of the database and blind custody.

[Supervisor intake](BlindIntake.md) checks the report before its claim.
The [publishing process](BlindVerdictReservation.md) takes the exposure
reservation after acquiring the chain lock. It repeats preflight before
applying a verdict, including on cached replay. Direct verifier-backed
submissions take the same reservation. Standalone preflight is a point-in-time check.
A busy database holds admission. Preserve receipts and claims for recovery.
A corrected database path changes the request identity. An existing record
claim still prevents automatic resubmission.

## Verification

A Windows Python 3.14 synthetic exercise passed 24 subprocess scenarios across
standalone preflight, direct submission and supervisor intake. It used the real
exposure store, projection claim and completion functions and qualification
check with two synthetic cases and six observations. Missing or pending
markers, a missing archive reservation, a changed report and an absent
database held submission. A competing writer could not acquire the database
during the simulated chain call. Native observations, checkout checks and
the final chain were simulated. No live qualification was attempted.
