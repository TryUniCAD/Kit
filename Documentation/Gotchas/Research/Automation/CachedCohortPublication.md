# A saved verdict can outlive its evidence

An unchanged validation report and a successful child exit can coincide with a later exposure withdrawal. A SQLite write in WAL mode may leave the main database file unchanged. A capture bundle can also change without modifying the report.

Keep a database connection across the child lifetime. Recheck its data version and the retained input digests before publishing. Reserve the ledger while publishing each field receipt. Reject stale results, preserve the original evidence and reconcile the change before reuse. The [supervisor exercise](../../../Changes/Research/Supervisor/Catalogue/Scheduling/Validation/CurrentCachedQualification.md#limits-and-checks) covers these boundaries.
