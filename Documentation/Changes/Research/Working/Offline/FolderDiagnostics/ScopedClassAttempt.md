# Plan one offline class identification attempt

Follow the [folder preparation procedure](ScopedFolderAttempt.md) with only
`workers.identify_class` configured. Keep the complete ordered parents, a
dedicated persistent store and a stop marker. Review the
[class selection constraint](../../../../../Gotchas/Research/Planning/ClassWorkerSelection.md).

Run `GapProgress.py --config Queue.json plan-class --gap GAP`. Check the
unique target, rank, job, parent digests, configuration, worker, reader
revision and any intake listing digest against the approved evidence.
Verify source custody and exclusions independently. Only the owner may
release the stop and run
`GapProgress.py --config Queue.json wake-class --gap GAP --plan-sha256 DIGEST`
with the returned plan digest. Preserve the store and receipts. Inspect
the decision and session before considering a changed attempt.

The session records `class_plan_sha256`. Ordinary recovery holds a result
if the listing disappears or changes before settlement. An unchanged
repeat adds no attempt. The command grants no capture or validation
authority. Synthetic process checks exercised both scopes, wrong scope,
changed pins, stop and repeat. A separate synthetic worker exercise
resolved matching records and held mixed reach in one attempt each.
