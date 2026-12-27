# Offline owner readiness receipt

`OwnerReadinessReceipt.py` binds five independently retained SHA-256 values into
a deterministic JSON receipt. Use Python 3.14, Git, and a private
local directory on a filesystem that supports hard links. The trusted local
Kit Git object store must contain `5f23e121926e6915d2e0801024ef7b7d2a641dc5`.

## Issue a receipt

Take the baseline identity from the independent freeze record. Take the other
four digests from the independently retained records for the exact snapshot,
standalone exposure backup, complete pin observations and owner-mode
readiness output. Copy the four files to a private, quiescent location before
running the helper. Keep SQLite writers closed and use a standalone export
without sidecars. Keep the readiness output bytes as published, including the
line endings. A matching SHA-256 cannot establish the provenance of a digest
computed from the only surviving copy of a file.

The original report must come from the pinned `IndependentRules.py` command
with `readiness --immutable-copy --owner-mode`, the backup digest and the
independently pinned snapshot and observations. Replay requires the same
report bytes, so use a platform that writes the original line endings.

```powershell
python -E -s -S -B "./OwnerReadinessReceipt.py" `
  --kit-repo $kitRepo `
  --baseline-sha256 $baselinePin `
  --snapshot $snapshotCopy --snapshot-sha256 $snapshotPin `
  --backup $exposureBackupCopy --backup-sha256 $backupPin `
  --observations $observationsCopy --observations-sha256 $observationsPin `
  --readiness $readinessCopy --readiness-sha256 $readinessPin `
  --output "$privateDirectory/Receipt.json"
```

The helper exports the fixed CLI and its imports from local Git objects,
checks the four independently supplied file digests, and runs owner-mode
readiness on private read-only copies. It compares all replay bytes before
publishing through an exclusive hard link. It requires positive, complete,
digest-verified observation coverage, matching training inventory, zero
issues and an empty hold roster. A persisted refusal on one slot can leave
the upstream report at `metadata_checked` while that slot remains held. The
receipt gate rejects that report.

The receipt contains the revision, five SHA-256 pins and the three upstream
states `eligibility`, `authorization` and `native_acceptance`, each
`not_established`. It grants neither capture nor verification authority. It
contains no paths or roster contents. The helper treats paths embedded in
metadata as comparison keys through the pinned CLI. It reads no CAD files.
Exit 0 publishes the receipt, exit 1 refuses it and exit 2 indicates invalid
or missing arguments. Use a new output path in a private directory with a .json filename.

## Reproduce the synthetic process checks

```powershell
python -E -s -S -B "./CheckOwnerReadinessReceipt.py" --kit-repo $kitRepo
```

The fixture creates 618 synthetic observations and a standalone SQLite backup
with the actual pinned schema. The process checks generate fresh reports
with the pinned CLI and then run the receipt helper as a separate process.
They cover missing or wrong pins, partial or excess observations, owner
holds, altered reports, backup sidecars, linked inputs and competing receipt
publication. The path keys name absent synthetic files. All 14 input artifacts
are checked for byte identity after execution.

See [Windows file timestamps](../../../../../../Gotchas/Research/Automation/WindowsFileStampComparison.md).

Pass every option once. The command rejects duplicate flags and requires a fresh JSON destination, excluding SQLite companion names. The 26 Windows process checks covered all three companion names and a duplicate digest option. All 14 input files retained their original bytes.

A receipt can match every observed frozen path even when none of those paths occurs in the snapshot metadata. Inspect the underlying comparison count separately before drawing conclusions about snapshot overlap.
