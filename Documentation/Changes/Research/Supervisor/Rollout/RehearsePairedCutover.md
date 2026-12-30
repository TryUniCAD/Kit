# Rehearse a paired recovery cutover

Use a synthetic direct child named `smoke-*` of `~/KitRecoveryRehearsals`. Provide empty History and Scratch directories, the pinned inspector sources in inspector, and a Generations.json catalogue with scope `synthetic_offline_rehearsal` and a generations mapping of two to 32 names. Each entry supplies the checkpoint, custody and pairing SHA-256 pins. Under `generations/<name>` keep Checkpoint.json, Custody.json, Manifest.json, Baseline.json and the [paired recovery](PairedRecovery.md) stage in stage/.

Run `python -ISB re/automation/InferenceGrid/Authoring/Independent/GapPromoteStaged.py initialize --workspace PATH --catalog-sha256 DIGEST --target a --expected-active absent --exclusive-custody`. Use the cutover or rollback action for subsequent switches.

The Windows synthetic process exercise passed 65 cases. A separate exercise rejected stale rollback and accepted a freshly paired earlier configuration with the current history preserved.

## Custody and verification

Each invocation requires `--exclusive-custody`. It holds `Deploy/Owner.sqlite3`,
which it shares with [deployment and recovery](DeployStagedGeneration.md), and acquires `.CutoverLock`.
The lock folder contains `Owner.json` with the name of its run. The names of
temporary pointer files contain the same name.
The flag is an operator attestation. Keep exclusive control of the workspace
and its inputs from before invocation through cleanup. The lock serializes
cooperating invocations. Access by other processes remains under the operator's
control, including writes by the same OS account.

Supply the retained catalog pin with `--catalog-sha256`, the target generation
with `--target`, and the retained active pointer pin with `--expected-active`.
Use `absent` for initialization. Cutover and rollback verify both generations
and require exact retention of existing exposure, training, frozen and refusal
rows, pending claims, and reservations. Rollback targets the immediate
predecessor of a cutover. Initialization verifies the target alone.

The promoter prepares the pending pointer and archives the prior pointer
before the final input checks. It rechecks both stages near the atomic pointer
operation and repeats the checks after the operation returns. It checks the
workspace lock, catalog, active pointer, and hash-addressed history at both
boundaries. It preserves an archive already written during an interrupted
attempt so an identical retry can reuse it.

## Read the result

| Exit | Status | Meaning |
| --- | --- | --- |
| 0 | `pointer_switched` | Publication returned successfully and post-publication verification and cleanup passed. |
| 2 | `blocked` | This invocation stopped before publication or observed the prior pointer after the atomic operation failed. It may have archived the prior pointer. |
| 3 | `pointer_switched_cleanup_failed` | Publication and post-publication verification passed. `cleanup_errors` identifies residual paths or failed cleanup operations. |
| 3 | `publication_unverified` | The atomic operation returned successfully (`publication: committed`) or its result was ambiguous (`publication: unknown`). `candidate_sha256` identifies the intended pointer. Reconcile the pointer and verified inputs under exclusive custody before retrying. |

These are synthetic filesystem and process results. Native CAD acceptance,
live recovery authority, and power-loss durability require separate evidence.

## Clear an abandoned lock

A promoter that was killed leaves `.CutoverLock` and its `.pointer-*` files.
The next promoter, deployment or recovery then stops without a change.

1. Confirm that no promoter process runs.
2. Compare `Active.json` with the intended generation.
3. Remove `.CutoverLock` and the `.pointer-*` files that contain the name in `Owner.json`.
4. Run the command again.
