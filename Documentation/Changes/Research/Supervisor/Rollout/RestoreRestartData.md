# Restore restart data for a synthetic deployment

The gap worker needs its watched folder to survey parts. The intake state supplies the current ranking and saved reads. Repair matching uses the registry output to find plans, receipts and results. The configuration backup contains the paths only.

Use the [staged deployment commands](DeployStagedGeneration.md) with the intake folder at `Parts`, its state at `Intake` and registry output at `Registry` directly under the synthetic workspace. Keep exclusive custody. Use synthetic inputs only. A successful scheduled recovery refreshes the runtime snapshot. Check the report for `runtime_backup_error` and retain the last intact backup if a refresh fails.

The snapshot records watched part files, intake records and registry files under `Inputs/` in the same manifest as the store. A second inventory checks for changes during the copy. The intake lock database, partial batches, temporary files and lock files stay out. Recovery stops the supervisor before it installs missing files. Each file is published without replacing an existing path. The current intake pointer comes last. Newer intake rankings can prune old cached parts and batches. Recovery recognizes [retired receipts](../../../../Gotchas/Research/Supervisor/Rollout/RetiredRegistryReceipts.md) and keeps surviving records.

## Limits

Keep the input directories stable. Removing a watched part can look like data loss and cause its restoration. An existing file with different bytes can be newer. Recovery preserves it and cannot diagnose silent corruption from a digest mismatch alone. An old backup without input records cannot reconstruct missing inputs. Recovery does not clear a surviving intake failure or authorize retries, native captures or model calls. The synthetic profile excludes external guard databases and live installations.

## Verification

On 31 December 2026, CheckGapDeploy.py at `a4923883e1` passed 22 commands across restartdata, reader, loss, lifecycle and crash. All five synthetic Windows supervisors stopped. No command reported a runtime backup error. The restartdata scenario blocked a cutover after loss, restored all three trees and preserved newer read and registry records. It restored an identical receipt for a second recipe while keeping the first receipt retired.

The process fixtures used Python, JSON and SQL subsets of `067c4ec98a`, `d320f3de5c` and `4e408c4ebe` to avoid packaging real parts. The proof records the synthetic source revisions and program digests. Its SHA-256 is `4454fde3b99b065bbb89554a53d1ac66a780c8a84820f480ba4b77033fc8f5af`. No live deployment, CAD application or model call was involved.
