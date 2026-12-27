# A copied exposure database can omit committed work

A database file copied during validation can look complete while recent training rows, reservations and projection markers remain in SQLite's write-ahead log. In a synthetic run, copying only the main file lost all committed exposure rows. This can make a previously seen case appear unused.

Use the [checked SQLite backup](../../../Changes/Research/Supervisor/Catalogue/Scheduling/Validation/ExposureStoreBackup.md) with an independently retained inventory. Reconcile any newer exposures before resuming validation.
