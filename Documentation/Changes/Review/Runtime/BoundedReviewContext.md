# Cache complete review context and enforce a shared budget

PR #428 merged as `ccd3e28ac6c300805a2da2f723d6cc6207d5de19`. The owner authorized a
controlled restart and budget verification. The owner accepted the measured $0.255783600 response-boundary stop, then requested
a maximum of $0.30. Reviews remain disabled pending the earlier stopping threshold.

## Measured cause

[Retained hosted receipts](ReviewContextAudit.json) show 234,335 source bytes in
seventy reads for one review. Policies account for 166,815 bytes. Each text page was
also sent as base64, adding 312,596 redundant characters. Policy reads appeared
inside changing tool histories; sixty-four continuation attempts and fifteen
simultaneous workers amplified consumption. Historical token counters were discarded.
The exact historical Pro allowance consumed cannot be recovered.

## Complete context and caching

Text is delivered once as UTF-8; binary keeps exact base64. Pages permit 16 KiB
instead of 4 KiB. Every changed source remains available on demand. No new byte cap,
file-count cutoff or artificial omitted-source condition is introduced.

The trusted host validates and puts complete required policy text in a stable prompt
prefix before variable PR data. Digest-bound delivery receipts account for that exact
inline text. Changed source and all existing coverage, reconstruction, revision and
approval requirements remain mandatory. No model conclusion or approval is cached.
Identical prefix bytes make caching possible, but backend cache hits are not guaranteed;
actual cached counters are retained. The current account CLI uses session-derived cache
affinity, so a stable prefix alone is not proof of cross-review hits.

The registry keeps GPT-6.1 Terra with medium reasoning and selects Standard service
instead of priority. The model has a shared five-minute safety deadline and at most
one continuation, with its remaining allowance carried into that continuation.

## Account-wide spending controls

The owner selected a $0.20 target, $0.25 limit per review and one shared $8 daily
API-equivalent budget across all workers. `ReviewTargetCents`, `ReviewBudgetCents`
and `DailyBudgetCents` in the reviewer registry contain those values.

A serialized reservation job allocates from the single UTC-day ledger before any
worker starts its account model. The protected environment variable `ACCOUNT_REVIEW_SPENDING_LEDGER` holds
one shared state. Reservations are written and read back under the common GitHub
concurrency lock before a worker can start. Settlement uses that same lock and
replaces each reservation with verified observed usage exactly once. Numeric
`ReviewBudget` and `ReviewUsage` artifacts retain the audit trail. Unknown or interrupted work retains its full reservation; a verified skipped
model releases it. PR artifacts cannot alter this environment variable. Failed ledger reads or writes
prevent admission. The reservation lock is released before model
execution, so concurrent workers share the allowance rather than each receiving $8.
New work is deferred when observed spending plus outstanding reservations fills the pool.
The ledger starts with instrumented runs; earlier unmetered account use cannot be priced.

The pinned CLI's native rollout budget checks work at provider-response boundaries.
The host also monitors session token counters while the model is running and stops the
container at the per-review estimate. This catches costs before final verdict emission.
A request already in flight can overshoot a threshold; this is not a guaranteed exact
billing ceiling. No further continuation is allowed with unknown or exhausted usage.
Budget exhaustion is reported as a paused review, not omitted data or code approval.

## Measurement and reports

The base Standard-rate estimate is `(uncached input + 0.05 * cached input + 5 * output)
/ 1,000,000` USD using [official API pricing](https://developers.openai.com/api/docs/pricing).
Reasoning output is not added a second time. This is an API-equivalent estimate, not an
API charge or a percentage of Pro allowance. API cache-write and long-context premiums
are not inferable exactly from aggregate CLI counters. Native opaque budget units may
also differ from this estimate; the live host counter is an independent guard.

`ReviewUsage/Usage.json` retains numeric counters, cache use, timing, pricing estimates,
budget state and prefix identity for thirty days. Raw prompts, session text and credentials
are never uploaded as usage. Interrupted counters remain explicitly incomplete.
GitHub job summaries report cache usage and target/limit crossings. Native PR checks
report a per-review or shared daily budget pause without granting code approval.

## Verification and remaining acceptance

Existing candidate process coverage is extended for UTF-8 and binary fidelity, stable
full policy prefixes, complete source availability, live container stopping, safe usage
retention, a shared multi-worker ledger and rejection of invalid shared state.
Pinned-client compatibility uses a local simulated provider, not the account service.
All 68 PR checks passed on `c582aea9ac9e1e96a7cc9e3d7195aaa756173bcf`. The owner-authorized
process run passed all 11 cases in 2.85 seconds on 2026-11-30 using Python 3.14.6 and
pytest 9.1.1. The tested runtime and fixture bytes exactly match the merged revision.
The command was `uv run --locked --no-sync python -m pytest tests/Policy/ReviewPublication/BudgetProcessTests.py tests/Policy/ReviewPublication/UsageProcessTests.py -q`.
These process cases use simulated clients and do not spend account model allowance.
Live budget stopping, cached-token counters, credential persistence and shared ledger
settlement were subsequently verified in the controlled run below. Native project
synchronization lacks project scopes.

## Live response boundary evidence

[Run 46471581361](https://github.com/TryUniCAD/Kit/actions/runs/46471581361) used
GPT-6.1 Terra medium Standard on an existing authorized request for PR #405. The host
guard stopped after 98.499 seconds with 2,516,871 input tokens, 2,392,192 cached input
tokens and 2,299 output tokens. The retained base estimate was $0.255783600, exceeding
the $0.25 reservation by $0.005783600. Credentials persisted successfully and the
shared ledger settled the full observed amount. All review runs are stopped.

The owner accepted the $0.005783600 response-boundary overshoot. The existing $0.25
guard remains unchanged. Native and host guards prevented further work and no
approval was issued for that interrupted review. The ledger then held $0.755783600
spent and no outstanding reservations, including $0.50 conservatively retained for
canceled requests with incomplete usage. This is estimated accounting, not an API bill.

The revised native and host guards stop at the $0.20 target, while admission still
reserves $0.25 from the shared $8 ledger. This leaves ten cents below the requested
$0.30 maximum. The account CLI cannot guarantee an exact monetary ceiling because
provider usage arrives at response boundaries. No broader restart is claimed until
the revised guard has passed a controlled hosted test.
