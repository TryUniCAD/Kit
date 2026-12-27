# A closed WAL database can have no sidecars

A SQLite database can retain a WAL-mode header after its last connection
closes and the sidecars disappear. A synthetic closed WAL database showed
this layout. Sidecar absence alone cannot distinguish it from a main
database file copied without its WAL.

For [frozen rule readiness](../../../Changes/Research/Supervisor/Catalogue/Scheduling/Validation/FrozenRuleReadiness.md),
supply an existing trusted standalone export in rollback mode. Prepare that
export separately under the store owner's control using a consistent SQLite
backup or export. For a standalone backup retaining a WAL header, supply the independently
retained backup file digest with `--backup-sha256`. Keep writers closed.
A new hash of a main file copied in isolation cannot establish completeness. Readiness
checks the file header and sidecar layout before opening SQLite in immutable
read-only mode.

See the [SQLite WAL documentation](https://www.sqlite.org/wal.html).
