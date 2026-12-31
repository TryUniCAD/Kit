# Verify the reporter after recovery

Use this check with the [synthetic deployment rehearsal](DeployStagedGeneration.md).
The check runs real supervisor processes with one synthetic job.
It does not authorize live recovery or establish native acceptance.

Use two supervisor revisions and a reader revision from the same local repository.
The second supervisor revision must contain `PipelineStatus.py` with `--model-calls` support and all files in its register.
Include `re/automation/CaptureTools/Catalogue/SolidWorks/RunSolidWorks.ps1` in a reduced source pack.
The reporter checks the file without running it.

Run this command with an unused output directory.

```powershell
& $python -B $checkGapDeploy --repo $repo --output $output --revision $installed --revision $candidate --reader-revision $reader --only fixforward --verify-current
```

The rehearsal moves both checkouts aside after the first correction fails.
Recovery must keep the failed generation stopped.
The next deployment stops after publication of the corrected pointer.
Recovery must rebuild both checkouts and start the corrected supervisor.
Another recovery must preserve its process ID.

The check stops the supervisor before running the reporter from its restored checkout.
Inspect `Proof.json` and the four reports under `fixforward`.
If verification fails, inspect the scenario error and the register before retrying in a new directory.

## Verification

On 2026-12-31 the private rehearsal against `d312cb8ba4` passed 20 deployment commands.
The supervisor sources came from `d320f3de5c` and `dc7305052f`.
The reader sources came from `4e408c4ebe`.

`Current.json` verified one completed job.
The store-only check and changed input each returned exit 3 without verified progress.
After input restoration, `Repeat.json` matched the current report except for supervisor age.
The two synthetic charges remained unchanged.
