# A SQLite companion filename can swallow a published report

The publication check once allowed an unused Exposure.sqlite3-wal beside
the evidence database. The report appeared after the command finished and
disappeared when SQLite reopened the store.

Choose a distinct JSON name. The [publication check](../../../Changes/Research/Supervisor/Catalogue/Scheduling/Validation/IndependentRuleReportPublication.md)
now rejects the store filename and its WAL, shared memory and journal
companions before opening the exposure ledger.
