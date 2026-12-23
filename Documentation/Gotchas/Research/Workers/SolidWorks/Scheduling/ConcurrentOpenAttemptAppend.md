# Concurrent open-attempt appends can fail

Expected: parallel native workers retain every completed open-attempt record in their shared telemetry file.
Observed: a continuous catalogue authoring worker failed with `IOException` because another process held `open-attempts.jsonl`.
The native process was still alive. The failure was a telemetry collision, not proof of invalid geometry or an application crash.

The writer now uses a bounded mutex keyed to the normalized log path. It preserves complete records and refuses a partial trailing record.
A genuine file-access failure still rejects the capture. If the operation also failed, both exceptions remain available.
Preserve the original failed capture and its checkpoint receipts. Do not repair or delete its telemetry to obtain success.
[Controlled process evidence](../../../../../Changes/Research/Supervisor/Catalogue/Scheduling/CatalogueOpenAttemptTelemetry.md) is separate from fresh native acceptance.
