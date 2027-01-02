# Inspect a retained exposure backup

Run `python -IB InspectExposureBackup.py --backup FILE --file-sha256 FILE_SHA256 --baseline BASELINE.json --baseline-sha256 BASELINE_SHA256 --store-sha256 INVENTORY_SHA256 --timeout 10` from the independent research tools directory. Retain the three fingerprints independently at the intended checkpoint. The baseline and inventory formats are defined in [the backup guide](ExposureStoreBackup.md).

The command rejects companion files, changed source bytes, mismatched pins, invalid schema, integrity failures and inconsistent training inventory. It inspects a fingerprint-verified temporary copy through SQLite immutable read-only mode without changing the SQLite header. Use a private temporary directory with access restricted to the operator; the operating system controls its permissions. A timeout is bounded to 60 seconds but operating system stalls can exceed it. Abrupt termination can leave temporary files.

The JSON receipt marks eligibility, recovery and freshness as `not_assessed`. A matching old backup cannot prove that later exposures are absent. Reconcile later history before validation or recovery. This command does not restore the store or establish native acceptance.

Use the [directional comparison](CompareExposureBackups.md) to check a second pinned checkpoint for missing or reassigned rows.

## Verification

A synthetic process smoke exercised a WAL-mode backup, each incorrect fingerprint, each companion-file suffix, a source mutation during inspection and unchanged source bytes. No live or held-out inputs and no CAD runtime were used.
