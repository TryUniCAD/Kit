# Paired recovery staging

Run `GapPairedRecovery.py` from the independent research tools directory. It combines the configuration rehearsal and a pinned offline exposure inspection.

## Inputs and custody

- Use a retained checkpoint JSON object with exactly four fields. `manifest_sha256` hashes the exact configuration backup's `Manifest.json` bytes. `file_sha256` hashes the exact exposure SQLite image. `baseline_sha256` and `store_sha256` are the canonical baseline and exposure inventory fingerprints used by the exposure tools.
- Obtain the expected SHA-256 of the checkpoint's exact bytes independently of the files offered for staging. Establish the checkpoint and its digest under protected custody at the coordinated capture point. Computing the expected digest from the offered checkpoint would establish only self-consistency. This CLI compares the supplied evidence with the independently supplied digest. Custody and capture coordination remain operator prerequisites.
- Use the configuration backup directory containing `Manifest.json` and its payload files, the standalone exposure backup, and the separately retained baseline JSON. Keep them outside the installation reference. Use the existing absolute installation directory recorded by the configuration manifest. The configuration rehearsal resolves original paths for binding and reads configuration bytes from the backup.
- Supply `InspectExposureBackup.py` and its SHA-256 `aa213978e6580d0c83e2b3b77f39a7312de9a14d8189cdf0dca54c407346a1a7` from revision `5f23e121926e6915d2e0801024ef7b7d2a641dc5`. Keep `BackupExposure.py`, `ExposureSchema.py` and `TrainingInventory.py` beside it. All four files must match the committed Git bytes, including line endings. The command checks each digest and runs only the verified copies in a temporary directory.

- Choose an absent destination under an existing, private directory. Use canonical absolute paths and lowercase hexadecimal fingerprints. Keep inputs stable during the check.

## Run

In PowerShell, set the variables below to the absolute paths and retained fingerprints from the procedure. Use the Python 3.14 interpreter and the CLI from this checkout.

```powershell
& $python -IB $pairedCli `
  --checkpoint $checkpoint --checkpoint-sha256 $retainedCheckpointSha256 `
  --config-backup $configBackup --exposure-backup $exposureBackup `
  --baseline $baseline --inspector $inspector --inspector-sha256 $inspectorSha256 `
  --installation-root $installationReference --destination $freshPrivateDestination
```

The check compares both snapshot fingerprints against the retained checkpoint. The inspector then checks the baseline binding, SQLite schema and integrity, training rows and inventory fingerprint. After the inspection succeeds, the configuration rehearsal validates the manifest and completes its private staging. The CLI copies the exposure image and checks the staged bytes before publishing `Pairing.json`.

A successful run exits 0 and prints the receipt. The destination contains the configuration rehearsal's numbered JSON files and `Inventory.json`, along with `exposure.sqlite` and `Pairing.json`. A blocked run exits 2. If a failure occurs during staging, partial artifacts can remain. Treat a complete `Pairing.json` and exit 0 as the success evidence. Use a fresh destination for a retry. The inspector timeout defaults to 10 seconds and accepts values greater than 0 through 60.

The receipt attests to the offline pair and the copied bytes. Eligibility, freshness and recovery are `not_assessed`. Capture coordination, later exposure reconciliation, operational readiness and authorization are outside the attestation.

## Repeat the synthetic smoke

Run `python -IB CheckGapPairedRecovery.py --repo PATH` with a local repository containing the pinned inspector revision.

The Windows Python 3.14 exercise passed 19 process cases, including a changed inspector dependency. Both components staged with matching bytes. An alternative configuration manifest and an unrelated exposure image each passed standalone checks with their own fingerprints and were rejected against the retained checkpoint. Negative cases also covered absent and incomplete inputs, duplicate checkpoint keys, checkpoint and inspector pin mismatches, wrong baseline and inventory bindings, overlap with the installation reference, and an occupied destination. Retained inputs were byte-identical after the run. The synthetic checkpoint and digest were generated together as fixtures, so this evidence covers checking the pairing, with independent custody outside the test.

See [Rehearse a paired recovery cutover](RehearsePairedCutover.md).
