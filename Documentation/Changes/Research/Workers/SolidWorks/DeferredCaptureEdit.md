# Verify one retained SOLIDWORKS capture edit

Run this research command after routine capture. Pass a per-case receipt and the retained SHA-256 values for that receipt and its parent case's `Routine.json`.

```sh
python -B re/automation/NativeAcceptance/VerifyCaptureSample.py plan --receipt PATH/receipt.json RECEIPT_SHA256 ROUTINE_SHA256 --seed 41 --output NEW_DIRECTORY
```

Repeat `--receipt` for up to sixteen candidates. The command checks the configured case, batch manifest, first save and measurement receipt. It selects the baseline with the most measured feature-tree operations. The receipt digest resolves ties. The plan records the full candidate list, selected archive digest and capture process identity.

Use `verify` with the same inputs and a new directory during an assigned Windows oracle slot. The existing native worker opens a private byte-identical copy in a fresh SOLIDWORKS session. The seed selects one independently driving positive linear dimension and one multiplier from 0.95, 0.98, 1.02 and 1.05. The worker writes the selection before editing and records rebuilds, body measurements and the saved edit. Success requires healthy features, the captured configuration and body count, a volume change after editing and recovery of the captured volume after restoration. The receipt covers only this archive and edit. The command does not enroll work in the capture scheduler.

Offline verification used retained P03 from the document-reopen comparison. Seed 41 selected the 44,588-byte baseline with SHA-256 `b07dd46f99aa18b9f4c39cbf08cd9019314d5bfe5296b5bca8c0518a33eecf99`. The process rejected an incorrect routine digest. These checks cover receipt admission and selection. Native edit validation awaits an assigned oracle slot.
