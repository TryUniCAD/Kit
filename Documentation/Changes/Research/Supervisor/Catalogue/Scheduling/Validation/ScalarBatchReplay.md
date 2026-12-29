# Preserve scalar history during automatic learning

For a [guarded freeze](ExcludeScalarSaves.md), set all four keys in the
working job's `learning` object. Use absolute `scalar_store` and `scalar_seal`
paths and the independently retained lowercase `scalar_store_sha256` and
`scalar_seal_sha256` digests. Keep the closed pair under exclusive custody
outside the rule cache. Omit all four keys for an unguarded freeze.

The learner checks each eligible slot before routing, passes the same
snapshot to the shared projector and checks again before returning the
batch. Projections and held proposals carry the two hashes in
`scalar_exclusions`. A history mismatch blocks reuse. Restore the exact
frozen pair or freeze and verify again with complete cumulative history.
[Held proposals](../../../../../../Gotchas/Research/Automation/ScalarProposalQualification.md)
still require independent evidence.

## Verification

The diff passed whitespace checks. The process case in
`IndependentRuleTests.py` exercises missing, partial and substituted inputs
and a matching SQLite ledger with an unsealed report. Both the single
source command and a two-source batch must fail before cache creation.
The batch must also leave standard output empty. Queue execution is pending. No native capture or successful field qualification is claimed.
