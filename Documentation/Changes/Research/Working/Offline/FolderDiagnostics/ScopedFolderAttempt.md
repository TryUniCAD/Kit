# Plan one offline folder attempt

For `identify_class`, use the [class procedure](ScopedClassAttempt.md).

Use this route when multiple ranked gaps share `read_folder_record`
and an owner has selected just one of them for a diagnostic. The
[ordinary wake](../../DurableGapProgress.md) considers the first eligible
job across the queue. A [folder worker alone cannot select a gap](../../../../../Gotchas/Research/Planning/FolderWorkerSelection.md).

## Prepare and review

Use a dedicated controller store under the operator's exclusive control.
Keep using that store across attempts. Preserve the full matched selection
and ranking bytes and their original row order. Supply the existing stop
marker and only the reviewed `workers.read_folder_record` command.
Omit the top-level `intake`, `rule_workers` and `experiments` settings.
A worker can still use its own `--intake` argument for staged source copies.
Review the [intake listing digest](FolderIntakeBinding.md) for that command.
[Alias changes](../../../../../Gotchas/Research/Planning/FolderAliasChanges.md)
can leave the ranking unchanged.

Use absolute executable, script and input paths. Supported interpreter
options before the Python script are `-B`, `-I`, `-IB` and `-X utf8`.
Pass worker option values as separate arguments. The trusted configuration
and worker remain owner-controlled. Verify their checkout, environment,
source custody, exposure history, retained saves and any approvals separately.

From `re/automation/InferenceGrid/Authoring/Independent`, inspect the plan.

```powershell
python -IB GapProgress.py --config $Config plan-folder --gap $Gap
```

The gap must identify exactly one folder decision. Review the zero-based
rank, job, reader revision, worker fingerprint, selection, ranking and
configuration hashes. The plan binds these values and the resolved
configuration, store and stop paths. Keep the approved `plan_sha256`
independently. Planning makes no claim and starts no worker. It may read
worker dependencies and open an existing ledger for SQLite recovery.
It does not assert eligibility or select individual parts within the gap.

## Dispatch and recovery

After reviewing the complete usable source roster and the reason to retry,
use the retained pin with the same configuration.

```powershell
python -IB GapProgress.py --config $Config wake-folder --gap $Gap --plan-sha256 $ReviewedPlan
```

The command reconciles the complete queue and attempts only the reviewed
job if queued. It checks the plan again before claim and worker release.
Missing or changed plan inputs prevent dispatch. Stop, concurrency limits,
existing holds and prior completion can yield a normal report without a
new attempt. A scoped wake never falls through to another job or creates
a new repeat generation for changed evidence. The returned status and
`next_action` still describe the entire queue. Check the target job's
session and [attempt manifest](DecisionAttemptManifest.md) for what ran.

An interrupted result is checked against its own plan on recovery, even
when a different folder triggers recovery. Changed inputs can invalidate
that result. Preserve earlier evidence and resolve the change before
replanning. The command grants no capture, qualification or repair credit.

## Verification

Run `python -IB CheckFolderPlan.py` on a supported controller host. A
synthetic recording worker selected the second of two folder jobs, left
the first queued, respected a stop and added no call on an unchanged
repeat. Changed selection, configuration and worker bytes were refused.
An ordinary wake then ran the first job.

A separate Windows process exercise interrupted a synthetic worker result
before settlement. Both jobs completed once after recovery. A generated
three-part fixture reached four Comments records through the SDK in one
attempt with no additional work on replay. The parts, ranking inputs,
catalogue, source permissions and capture metadata were synthetic. No
original parts, unseen cases or native sessions were used.
