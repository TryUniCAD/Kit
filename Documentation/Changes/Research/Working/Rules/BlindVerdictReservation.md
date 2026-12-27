# Keep the exposure reservation through verdict application

Use the [verifier-backed submission options](BlindRuleSubmission.md#check-a-verifier-backed-evaluation).
The chain requires the original record and digest, evaluation directory,
report and digest, slot and exposure store for verifier-bound validation.
The supervisor supplies its configuration and digest together. Standalone
gate evaluation cannot authorize a verifier-backed candidate.

The chain takes its own lock first and reserves the exposure writer without
waiting. A busy reservation exits 75 before knowledge changes. Supervisor
intake releases the provisional claim and receipt on that specific result.
After admission, the gate runs in the publishing process. The chain checks
the report again before applying a fresh or cached verdict. The knowledge
store retains the admission inputs for a validated candidate and checks
the sealed report on subsequent lookup. Keep those paths available and
owner-controlled. Existing verifier-backed verdicts without this history
require a fresh admission. Unbound evaluations retain their earlier path.

## Process evidence

A synthetic verifier-backed candidate without a ledger or report previously
passed direct chain invocation. Both the wrapper and direct chain now refuse
it. A separate Windows exercise used the real SQLite projection ledger,
two synthetic cases and six observations. It checked retry after contention,
a pending replay while waiting on the chain lock and writer exclusion after
the submitter was killed. The gate held the synthetic candidate. This does
not qualify unseen parts or establish native acceptance.
