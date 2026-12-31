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

Use `--expected-active absent` for the first deployment. Run `recover` after a restart, a lost installation or an interrupted deployment. You can repeat it on a schedule. It leaves a healthy supervisor alone and refreshes the runtime backup. Before it reports `healthy`, it checks the files of the supervisor and reader checkouts. If a file is missing or changed, it stops the supervisor and rebuilds the checkout.

## Behavior

1. `deploy` stops the supervisor with its stop marker and waits for its lock.
2. It backs up the guard status, work store, call budget, exposure history and [restart data](RestoreRestartData.md).
3. It moves the active pointer and installs the staged configuration bytes at their original paths.
4. It rebuilds a missing or changed supervisor or reader checkout from its pack and checks the files of each role.
5. It starts `SuperviseResearch.py` and waits for a finished gap wake and a finished repair pass.
6. By default, if the candidate fails, it stops the supervisor, moves the pointer back and starts the predecessor.

For a persistent hold instead of automatic rollback, see [Fix-forward deployment](FixForwardDeployment.md).

Long work is not a fault while the supervisor reports. The result then has `first_work_finished: false`.

One revision can serve the supervisor and the reader. They then share one checkout, and the command builds it from both packs.

The command does not replace an existing store or exposure history. It holds with the supervisor stopped when a rollback would withdraw history. Deploy a corrected generation to continue from a hold. If that generation fails too, the command holds again, because its predecessor failed before. It does not remove the stop marker of an operator.

A restored call budget is closed. The remaining allowance becomes one unsettled reservation, because later charges are unknown. The owner must reconcile it before the repair pass can call a model:

1. Compare the provider records with the rows of `Store/GapRepairBudget.json`.
2. Set `budget.charged` in `Store/GapRepairs.json` to the reconciled total.
3. Set `calls` on the reservation and keep the row.

If you omit step 2, the budget is lower than the last report. The command then closes it again.

## Lost runtime records

Each new runtime backup is compared with the last intact one before it replaces it. The command refuses the new backup in these cases:

- A stored object, a finished attempt, a report, the guard status or a database is missing.
- The call budget is missing, unreadable, or lacks a recorded charge.
- The call budget is lower than the charges of the last repair report.
- The ledger lacks its last recorded event, or the exposure history lacks a row.

`deploy` then returns `blocked` before it stops the supervisor. `recover` stops the supervisor, restores the missing files and closes the call budget. It keeps every record that survived, because that record can be newer than the backup. This also applies to the guard status and the exposure history after a loss of the complete store. An interrupted restore continues with the files that are still absent. A database that exists but lacks history is not replaced. The result is `held`, and the active pointer does not move.

If a staged report shows more charges than the budget, the journal retains the reported total before shutdown. Recovery closes the allowance even if a later report shows fewer charges. It clears the journal entry after the budget covers both the recorded total and the configured limit.

Before reusing a backup directory, the command verifies each file against the manifest. It moves a damaged directory aside and installs the fresh copy.

A restored exposure history ends at the last backup. Rows that were added after that backup are unknown. The `restored` list names `Exposure.sqlite` in this case.

## Interrupted runs

Run `recover` again after any interruption.

- A first deployment that ended before the pointer moved starts again with the same target.
- A rollback continues from its last step. The failed candidate does not start again, also after a held rollback.
- A cutover that ended before the pointer moved returns to the active generation.
- A corrected deployment that ended before the pointer moved returns to its hold. This includes a failed first generation without a predecessor.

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

`CheckGapDeploy.py` runs unmodified supervisor, gap and repair processes with synthetic parts and an offline worker. On 2026-12-31, all 20 scenarios and their 86 commands passed at tool revision `53be1c20cd`. The check used supervisor revisions `067c4ec98a` and `d320f3de5c` and reader revision `4e408c4ebe`. The scenarios cover these cases.

- First deployment, automatic cutover and long first work
- Automatic rollback after a supervisor exit and after a held repair pass
- Recovery after a killed supervisor, and after a lost installation with lost checkouts
- Partial loss of the budget, evidence, stored objects, exposure history and journal, and damaged backups
- A deployment killed before, during and after the pointer change, and a first deployment killed twice before its pointer
- A rollback killed on both sides of its pointer, without a second start of the failed candidate
- A live, a killed and an unidentified standalone promoter
- One revision for the supervisor and the reader, with missing reader files that git reports as clean
- A hold when a rollback would withdraw history, then a corrected deployment
- Loss of the store alone, with a later guard status and later exposure rows that survive, and an interrupted restore
- A budget from an older backup against a higher charge in the repair report, and a reconciled reservation
- A corrected deployment from a hold: killed before and after its pointer, refused, and failed
- A running supervisor with a held worker, and one that lost its reader files
- [A lower repair report after recovery detected a stale budget](../../../../Gotchas/Research/Supervisor/Rollout/RepairReportDropsCharges.md)
- [An interrupted correction after the first generation failed](../../../../Gotchas/Research/Supervisor/Rollout/FirstGenerationHasNoRollback.md)
- [A damaged backup with the same manifest as the fresh copy](../../../../Gotchas/Research/Supervisor/Rollout/MatchingManifestHidesDamage.md)
- Refusal of concurrent and interrupted deployments, and respect for an operator stop

The partial loss, promoter, first deployment, rollback and shared revision scenarios fail on the earlier revision `f68a84a8ad`. The store, charges, forward and reader scenarios fail on `2b6182510f`. The `race`, `firsthold` and `damagedcopy` scenarios reproduced the three failures on `e384d7289d`.

Eight parallel scenarios need approximately 3 GB of free disk space. Use a lower `--parallel` value when less is available.

## Limits

These are synthetic Windows process results. No live installation, native application or model call was used. Only the synthetic Parts, Intake and Registry directories are covered by the restart snapshot. An intake that failed twice without its reader keeps `Failure.json` in the intake state folder. It stays stopped after the reader is rebuilt, until that file is removed or the parts change. A reader outside `Checkouts` is not restored, and the result names it as `reader_outside_backup`. Loss of power during a write was not exercised. A promoter from before the shared lock is detected only while its `.CutoverLock` exists. Adoption on the live installation requires its owner, a protected catalogue pin and removal of the synthetic workspace restriction.
