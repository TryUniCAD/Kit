# A closed WAL database can have no sidecars

A SQLite database can retain a WAL-mode header after its last connection
closes and the sidecars disappear. A synthetic closed WAL database showed
this layout. Sidecar absence alone cannot distinguish it from a main
database file copied without its WAL.

For [frozen rule readiness](../../../Changes/Research/Supervisor/Catalogue/Scheduling/FrozenRuleReadiness.md),
supply an existing trusted standalone export in rollback mode. Prepare that
export separately under the store owner's control using a consistent SQLite
backup or export. If journal-mode conversion is necessary, apply it to the
standalone export and close all writers before using the copy. Readiness
checks the file header and sidecar layout before opening SQLite in immutable
read-only mode.

See the [SQLite WAL documentation](https://www.sqlite.org/wal.html).
