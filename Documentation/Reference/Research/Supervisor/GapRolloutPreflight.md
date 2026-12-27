# Gap rollout preflight

This read-only preflight helps an operator inspect a stopped supervisor before deployment or rollback.
It checks supplied evidence and prints a JSON report. It does not change the installation.

## Inputs

The installation root must contain `Guard`, `Output`, and `Store` directories.
The current supervisor configuration is `Guard/SupervisorConfig.json`.
The candidate configuration must be a separate file and bind to the same guard, output, and store.
Both repair configurations must pin their registry configuration by SHA-256.

Prepare an approval JSON object with `revision`, `checkout`, `config_sha256`, `supervisor_sha256`, `controller_sha256`, `exporter_sha256`, `dispatcher_sha256`, and `provider_sha256`.
Use an absolute checkout path, a full lowercase commit ID, and lowercase SHA-256 digests.
The dispatcher and provider digests cover the final argument of each configured command.

Prepare a complete Windows process inventory after the stopped supervisor report.
Use an object with `captured_at` in Unix seconds, `complete: true`, and a nonempty `processes` array.
Each row requires `ProcessId`, `Name`, and `CommandLine`.
Retain null command lines. The inventory must be no more than 120 seconds old.
Supply the cost observer report produced after the stop, no more than 300 seconds old.
The budget ledger must exist, even if it is an empty array.

## Run

Choose the paths for the installation and the prepared evidence.
The following names are placeholders, not supplied files.

```text
python -IB re/automation/InferenceGrid/Authoring/Independent/GapRolloutPreflight.py --live-root <installation> --candidate-config <candidate.json> --approval <approval.json> --processes <processes.json> --cost-report <cost-report.json> --stop-reason <exact-stop-reason>
```

Repeat `--worker-marker` for renamed workers or wrappers.
Keep the stop fence in place while preparing and reviewing evidence.
Use the same procedure with the intended rollback configuration as the candidate.

## Result and limits

Exit 0 means the supplied evidence cleared the checks. Exit 2 means blockers were found or arguments were invalid.
The JSON report lists blocker codes, sources, and details. It limits displayed blockers to 200 while retaining the total count.
Resolve each blocker and collect fresh evidence before another scan.
A matching worker, Codex or SOLIDWORKS process blocks the scan. An opaque Python or shell process also blocks it.

The script consumes an operator-supplied Windows inventory; it does not collect or authenticate process evidence.
It validates a manifest pin's syntax, not the complete isolated manifest. It does not prove checkout cleanliness or billing accuracy.
File stamps detect some concurrent changes, but the scan is not an atomic snapshot or a lock.
A clear result is point-in-time evidence, not authorization to deploy, a deployment, or a rollback test.
See [guard deployment snapshot](../../../Gotchas/Research/Workers/SolidWorks/Operations/GuardDeploymentSnapshot.md) for running guard ownership.

For an offline configuration backup check, see [gap configuration recovery rehearsal](GapRecoveryRehearsal.md).
