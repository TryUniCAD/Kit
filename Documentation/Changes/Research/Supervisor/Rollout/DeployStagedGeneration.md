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
4. It rebuilds a missing or changed supervisor or reader checkout from its pack and checks its revision.
5. It starts `SuperviseResearch.py` and waits for a finished gap wake and a finished repair pass.
6. If the candidate fails, it stops the supervisor, moves the pointer back and starts the predecessor.

Long work is not a fault while the supervisor reports. The result then has `first_work_finished: false`.

The command does not replace an existing store or exposure history. It holds with the supervisor stopped when a rollback would withdraw history. Deploy a corrected generation to continue from a hold. It does not remove the stop marker of an operator.

A restored call budget is closed. The remaining allowance becomes one unsettled reservation, because later charges are unknown. The owner must reconcile it before the repair pass can call a model.

## Read the result

| Exit | Status                                         | Meaning                                                             |
| ---- | ---------------------------------------------- | ------------------------------------------------------------------- |
| 0    | `saved`                                        | The source pack was written                                         |
| 0    | `deployed`, `recovered`, `healthy`, `stopped`  | The active generation runs, or an operator stop marker is respected |
| 2    | `blocked`                                      | The request was refused before a change                             |
| 3    | `held`                                         | The supervisor is stopped and an owner must act                     |
| 4    | `rolled_back`                                  | The candidate failed and the predecessor runs again                 |

## Verification

`CheckGapDeploy.py` runs unmodified supervisor, gap and repair processes with synthetic parts and an offline worker. On 2026-12-30, all 8 scenarios and their 26 commands passed at tool revision `d2de084d14`, with supervisor revisions `067c4ec98a` and `d320f3de5c` and reader revision `4e408c4ebe`. They cover:

- First deployment, automatic cutover and long first work
- Automatic rollback after a supervisor exit and after a held repair pass
- Recovery after a killed supervisor, a lost installation with lost checkouts, and a deployment killed before or after the pointer moved
- A hold when a rollback would withdraw history, then a corrected deployment
- Refusal of concurrent and interrupted deployments, and respect for an operator stop

## Limits

These are synthetic Windows process results. No live installation, native application or model call was used. The intake folder, intake state and registry output are not in the backups. A reader outside `Checkouts` is not restored, and the result names it as `reader_outside_backup`. Loss of power during a write was not exercised. Adoption on the live installation requires its owner, a protected catalogue pin and removal of the synthetic workspace restriction.
