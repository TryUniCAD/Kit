# Wait for completed reader investigations before export

A gap repair pass now checks the local job state before exporting an unbound
reader investigation. A queued, running or held investigation appears as
waiting in `GapRepairs.json`. The pass moves on without writing a claim,
caching a refusal, reserving calls or starting an export process for that job.

No configuration changes are required. The next pass checks the state again.
Only a completed report with a result digest can reuse a reader refusal.
Older cache entries that lack that digest are ignored. If the result is
unavailable, the exporter runs without reusing or saving a refusal.
Completion during a pass can therefore wait until the following pass.
A missing job or an unreadable database takes the usual export path.
The exporter still decides whether the report, source pins and reader cause
are valid. Existing ticket collection and direct tool repairs are unchanged.

## Evidence

On 26 December 2026 the read-only query on the Windows supervisor ledger
identified 18 queued investigations, one running and one waiting for evidence.
All ten completed jobs remained candidates for export. The 30 lookups took
about 17 ms together. A second observation verified all 12 completed result
digests, including two jobs that had finished between observations. Missing-job and missing-database probes both deferred
to export. This measurement excludes the rest of the pass.

The `reader_wait` scenario in `CheckGapModelRepair.py` exercises the transition
from waiting to a completed report with a stale refusal on both passes.
It checks for duplicate dispatch using a fixture provider. The ledger observation does not establish a model repair,
a deployment or native acceptance.
