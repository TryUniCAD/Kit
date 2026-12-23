# Duplicate planning claim prose can exceed the strict source budget

Expected: a small added task remains fully readable by the generated-view reconstruction process.

Observed: PR509 Links.json was 159251 bytes, but the existing real process fixture serializes it with two-space indentation, producing 160607 bytes before its additional edit. The unchanged collector rejects individual sources above 160000 bytes, so it correctly reports incomplete coverage. Canonical source hashes alone do not repair an oversized reviewed input.

Workaround: retain complete task/scope metadata in the task-owned DeliveryTask.json and owning register, with concise planning cross-links. Keep all ownership, dependencies, delivery and exit requirements traceable. Measure the fixture serialization size as well as raw bytes. Do not raise the collector limit, omit inputs or weaken the completeness assertion. See the [original failed job](https://github.com/TryUniCAD/Kit/actions/runs/47517469410/job/145666137481).
