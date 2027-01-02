# Follow experiment requests after a registry drain

AUTO-3d belongs to Codex on the #974 registry branch. It connects the owner
to the [wake selector](RegistryExperimentWake.md). The exit requires a
drained owner to pick up a new request once, publish its result, settle a
withdrawal and preserve the charge count after restart.

## Owner operation

Use the existing authorized Windows owner checkout, guard and
[experiment configuration](../RegistryExperimentIntake.md). Run the normal
registry to a clean drain on this revision first. From the same checkout,
the authorized owner can then run the following command.

```powershell
python -B re/automation/InferenceGrid/Authoring/Independent/RegistryQualification.py RegistryQualification.json --follow-experiments
```

Keep the original preflight options. The default one-shot command still exits
on drain. The read-only probe and follow mode are mutually exclusive.
The follower checks for work every 30 seconds. It reports refusals and
withdrawn charges even when no batch is eligible. Each turn selects only
experiment cases and uses the existing capacity, guard, desktop admission,
charge and receipt paths. It does not retry the ordinary plan.

Normal and following owners on this revision share an exclusive registry
lock. Stop any older owner before changing revisions. The follower writes
the selected key under ProgressCapture/RegistryWakes before processing.
An unchanged, already attempted batch stays held. Other requests can proceed.
The output or guard Stop.json ends the wait. An interrupted, unsettled or
changed drain requires owner reconciliation and a normal drain before resume.

## Evidence

Source review compared the wake selector and desktop callback against
5b336d9f6a. The follower uses the same pinned request and ledger boundary,
then checks the selected key again before recording it. No local tests, CI
or native launches ran. Execution on an authorized owner and training
returns to the originating gaps remain unverified.
