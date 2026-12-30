# Deploy and recover a staged generation

`GapDeployStaged.py` joins the [paired backups](PairedRecovery.md) and the [pointer cutover](RehearsePairedCutover.md) to a running supervisor. It installs the staged bytes, starts the supervisor, checks its work and returns to the predecessor when the candidate fails. It accepts synthetic workspaces under `~/KitRecoveryRehearsals/smoke-*` only.

## Workspace

Use the layout of the pointer cutover. Add these items:

- `Installation/Guard/Status.json` with the reviewed guard status. Every generation names this one installation.
- `SourceBackups/<role>-<revision>.pack` for each supervisor and reader revision. The `backup-source` action writes it from an existing repository.

The command creates `Checkouts`, `RuntimeBackups` and `Deploy`. Keep the workspace on a different disk from the installation if a disk loss must be survivable.

## Run

Use the Python environment of the supervisor, with `pywin32`.

```powershell
& $python -B $deployCli backup-source --workspace $workspace --role supervisor --repository $repo --revision $revision --exclusive-custody
& $python -B $deployCli backup-source --workspace $workspace --role reader --repository $repo --revision $readerRevision --exclusive-custody
& $python -B $deployCli deploy --workspace $workspace --catalog-sha256 $catalog --target b --expected-active $activeSha256 --exclusive-custody
& $python -B $deployCli recover --workspace $workspace --catalog-sha256 $catalog --exclusive-custody
```

Use `--expected-active absent` for the first deployment. Run `recover` after a restart, a lost installation or an interrupted deployment. You can repeat it on a schedule. It leaves a healthy supervisor alone and refreshes the runtime backup.

## Behavior

1. `deploy` stops the supervisor with its stop marker and waits for its lock.
2. It backs up the guard status, work store, call budget and exposure history.
3. It moves the active pointer and installs the staged configuration bytes at their original paths.
4. It rebuilds a missing or changed supervisor or reader checkout from its pack and checks the files of each role.
5. It starts `SuperviseResearch.py` and waits for a finished gap wake and a finished repair pass.
6. If the candidate fails, it stops the supervisor, moves the pointer back and starts the predecessor.

Long work is not a fault while the supervisor reports. The result then has `first_work_finished: false`.

One revision can serve the supervisor and the reader. They then share one checkout, and the command builds it from both packs.

The command does not replace an existing store or exposure history. It holds with the supervisor stopped when a rollback would withdraw history. Deploy a corrected generation to continue from a hold. It does not remove the stop marker of an operator.

A restored call budget is closed. The remaining allowance becomes one unsettled reservation, because later charges are unknown. The owner must reconcile it before the repair pass can call a model. Set `calls` on the reservation and keep the row.

## Lost runtime records

Each new runtime backup is compared with the last intact one before it replaces it. The command refuses the new backup in these cases:

- A stored object, a finished attempt, a report, the guard status or a database is missing.
- The call budget is missing, unreadable, or lacks a recorded charge.
- The ledger lacks its last recorded event, or the exposure history lacks a row.

`deploy` then returns `blocked` before it stops the supervisor. `recover` stops the supervisor, restores the missing files and closes the call budget. A database that exists but lacks history is not replaced. The result is `held`, and the active pointer does not move.

A restored exposure history ends at the last backup. Rows that were added after that backup are unknown. The `restored` list names `Exposure.sqlite` in this case.

## Interrupted runs

Run `recover` again after any interruption.

- A first deployment that ended before the pointer moved starts again with the same target.
- A rollback continues from its last step. The failed candidate does not start again, also after a held rollback.
- A cutover that ended before the pointer moved returns to the active generation.

Deployment, recovery and the standalone promoter share the lock `Deploy/Owner.sqlite3`. Windows releases it when its process ends. Each lock folder and temporary pointer names the run that made it. Recovery removes only the files of the run that its journal names. It returns `blocked` for a lock of a standalone promoter or a lock without an owner. [Reconcile that promoter](RehearsePairedCutover.md#clear-an-abandoned-lock) first.

## Read the result

| Exit | Status                                         | Meaning                                                             |
| ---- | ---------------------------------------------- | ------------------------------------------------------------------- |
| 0    | `saved`                                        | The source pack was written                                         |
| 0    | `deployed`, `recovered`, `healthy`, `stopped`  | The active generation runs, or an operator stop marker is respected |
| 2    | `blocked`                                      | The request was refused before a change                             |
| 3    | `held`                                         | The supervisor is stopped and an owner must act                     |
| 4    | `rolled_back`                                  | The candidate failed and the predecessor runs again                 |

## Verification

`CheckGapDeploy.py` runs unmodified supervisor, gap and repair processes with synthetic parts and an offline worker. On 2026-12-30, all 13 scenarios and their 56 commands passed at tool revision `bd5dbc8b50`, with supervisor revisions `067c4ec98a` and `d320f3de5c` and reader revision `4e408c4ebe`. They cover:

- First deployment, automatic cutover and long first work
- Automatic rollback after a supervisor exit and after a held repair pass
- Recovery after a killed supervisor, and after a lost installation with lost checkouts
- Partial loss of the budget, evidence, stored objects, exposure history and journal, and damaged backups
- A deployment killed before, during and after the pointer change, and a first deployment killed twice before its pointer
- A rollback killed on both sides of its pointer, without a second start of the failed candidate
- A live, a killed and an unidentified standalone promoter
- One revision for the supervisor and the reader, with missing reader files that git reports as clean
- A hold when a rollback would withdraw history, then a corrected deployment
- Refusal of concurrent and interrupted deployments, and respect for an operator stop

The partial loss, promoter, first deployment, rollback and shared revision scenarios fail on the earlier revision `f68a84a8ad`.

## Limits

These are synthetic Windows process results. No live installation, native application or model call was used. The intake folder, intake state and registry output are not in the backups. A reader outside `Checkouts` is not restored, and the result names it as `reader_outside_backup`. Loss of power during a write was not exercised. A promoter from before the shared lock is detected only while its `.CutoverLock` exists. Adoption on the live installation requires its owner, a protected catalogue pin and removal of the synthetic workspace restriction.
