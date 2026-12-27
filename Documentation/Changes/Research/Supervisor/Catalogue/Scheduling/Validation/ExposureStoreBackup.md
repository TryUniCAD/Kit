# Back up independent validation history

Run from the independent research tools directory with an independently retained full frozen record and a trusted inventory fingerprint for the same recovery point.

```sh
python -IB BackupExposure.py --source STORE --output NEW_FILE --baseline BASELINE.json --baseline-sha256 BASELINE_ID --store-sha256 INVENTORY_SHA256 --timeout 10
```

The baseline ID hashes the full record, not the freeze summary. For each fingerprint use SHA-256 over compact UTF-8 JSON with sorted keys, unescaped non-ASCII characters and no non-finite numbers. Supply lowercase hexadecimal digests. The inventory object has three keys. Each value contains every row as an array, ordered lexicographically by all columns shown.

| Key | Columns in order |
| --- | --- |
| exposure | worker, token, owner |
| frozen | identity, payload (exact stored text) |
| refused | baseline, slot, reason |

Retain the inventory independently at the intended checkpoint. Deriving it from a suspect copy cannot reveal missing history.

SQLite captures committed changes including the write-ahead log. The command checks integrity, schema, the baseline, training roster and complete inventory before publishing by exclusive hard link. Use an existing private directory supporting hard links and a fresh destination without SQLite companion files. The timeout defaults to 10 seconds and accepts values above zero through 60 seconds. Operating system stalls can exceed it. Abrupt termination can leave temporary files.

The receipt records the file, baseline and inventory digests. Recovery and eligibility remain unassessed. Keep validation suspended until later exposures and any interrupted work are reconciled. This command never restores a store.

## Evidence

Run `python -IB CheckExposureBackup.py` from the same directory. The synthetic process check preserved committed WAL rows, including pending and completed projections, and rejected changed pins, extra tables, stale companion files and lock timeouts. A separate synthetic replay accepted two sealed cases from the snapshot and rejected a missing completion marker. No live recovery or native acceptance was exercised.

Inspect an existing backup without restoring it using the [offline inspection command](InspectExposureBackup.md). Its receipt does not assess freshness, recovery or eligibility.
