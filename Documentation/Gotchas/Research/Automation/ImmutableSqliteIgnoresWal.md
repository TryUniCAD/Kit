# Immutable SQLite inspection ignores write-ahead logs

## Expectation

A read-only SQLite connection may be expected to include committed records in a neighboring write-ahead log.

## Actual behavior

SQLite immutable mode assumes the database file cannot change and ignores its write-ahead log. A main-file copy can therefore omit committed exposure history. The synthetic backup smoke uses a standalone snapshot and rejects companion files before inspection.

## Workaround

Create a checked standalone snapshot with [the backup procedure](../../../Changes/Research/Supervisor/Catalogue/Scheduling/Validation/ExposureStoreBackup.md). Retain independent file and inventory fingerprints. Inspect only that snapshot with [the offline inspector](../../../Changes/Research/Supervisor/Catalogue/Scheduling/Validation/InspectExposureBackup.md), and reconcile later exposure before use.
