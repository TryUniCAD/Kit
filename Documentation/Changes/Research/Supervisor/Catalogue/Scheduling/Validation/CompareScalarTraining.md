# Compare scalar history with frozen training

Use this offline diagnostic to check how many scalar source hashes appear
as exact archive identities in the active workers' training rows. It
prints aggregate counts only. No case files, capture workers or live
ledgers are needed.

## Inputs

Use a private working area with restricted temporary storage. Have the
owner supply two closed, consistent SQLite backups, the scalar seal from
the same publication and the five independently retained SHA-256 values.
Confirm the intended recovery point and that the scalar publisher drained
its pending work. A main file copied from a live WAL database can omit
committed rows. Follow the [backup procedure](ExposureStoreBackup.md).

Three hashes cover the exact scalar database, scalar seal JSON and
exposure backup bytes. The other two identify the canonical frozen record
and the complete logical exposure inventory as defined by the
[backup inspector](InspectExposureBackup.md). A frozen record digest alone
does not cover reservations or later store changes.

From `re/automation/InferenceGrid/Authoring/Independent`, supply absolute
paths and lowercase digests.

```powershell
python -IB CompareScalarTraining.py `
  --scalar $ScalarBackup --scalar-sha256 $ScalarFileHash `
  --seal $ScalarSeal --seal-sha256 $SealFileHash `
  --exposure $ExposureBackup --exposure-sha256 $ExposureFileHash `
  --baseline-sha256 $FrozenRecordHash --store-sha256 $StoreHash
```

The command checks both schemas and integrity on private read-only
copies. It reproduces the scalar checkpoint in insertion order, reconciles
the frozen worker roster and verifies every active training pin. It
rechecks the supplied files before printing. Hold the inputs under
exclusive custody throughout the comparison. The checks cannot establish
that separately supplied files belong to one recovery point.

## Results and limitations

Exit 0 prints one JSON object. `observed` counts distinct scalar digests.
`present_any_active` counts each digest once across all active workers.
`present_all_active` requires a match in every active worker.
`missing_from_all_active` counts digests absent from the union.
Held workers are reported separately and excluded. Only exact
`archive:` tokens owned by `training` count. Matching `source:` and
`resolved:` strings do not establish archive identity.

Exit 3 with empty stdout indicates a refusal, including an empty scalar
history, no active workers, a companion file, an invalid seal, a changed
pin or [training drift](../../../../../../Gotchas/Research/Automation/ScalarOverlapAfterFreeze.md).
The database checks have a 60-second deadline. Operating system stalls
can take longer. Abrupt termination may leave private temporary files.

Counts describe the supplied snapshots only. Missing matches do not
establish unseen status. Historical completeness, eligibility, capture
authority, retry admission and native acceptance require separate evidence.
Adding modules to the independent gate changes the next freeze's file
roster. Use the original pinned checkout for existing validation runs.

## Process checks

Run `python -IB CheckScalarTraining.py` from the same directory. The
synthetic scalar ledger and seal covered three digests. Two active
workers and one held worker produced one match in the union and none
in the intersection. Wrong file, baseline and store pins, changed
training with new snapshot hashes, an exposure companion and a new
unsealed scalar row all withheld counts. The existing backup and
directional comparison exercises also passed. No live history, unseen
cases, original parts or native sessions were used.
