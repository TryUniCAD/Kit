# Bind qualified field reads to completed validation

Run the [independent rule gate](../DisjointRuleValidation.md) with a fresh
baseline. At the end of verification, the owner commits a digest of the
canonical JSON report in the same SQLite transaction as the successful
case markers. The digest covers the baseline, snapshot, source pins,
observations, verdicts and remaining report fields. Whitespace and object
key order do not affect it.

Use the same trusted exposure database for field selection and reading.
Automatic selection checks the qualifying slots before using training
controls. An explicit field read checks its slot before looking up case
evidence and again before returning. Both require the recorded report,
unchanged training ownership and complete projections for at least two
distinct sources. Existing remeasurement and ownership checks still apply.

The marker records completion of the comparison. It cannot establish
who controls the database or whether report export succeeded. Preserve
older reports as historical evidence. A missing marker requires new
independent qualification. Never create markers from historical files.

Eight synthetic replay scenarios exercised the SQLite completion transaction
and qualified reader with substitute measurements and projections. A
completed report and its reformatted copy passed. Pending claims, a
missing marker, a changed report, a reactivated case, withdrawn ownership
and a changed comparison were rejected. The eleven interruption scenarios
and six training inventory scenarios passed separately. Native validation
and real original-part replay remain open.
