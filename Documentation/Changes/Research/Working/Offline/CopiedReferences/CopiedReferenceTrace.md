# Trace copied reference runs in reader probes

Use the [reader stop worker](../OfflineReaderStopWorker.md) with reader
`4e408c4ebe49f6057fd63ee7dd2276daee17b94b`.
In the per-source JSON under `Probes`, look for `neutral.copied_references.events`.
An event records a timeline feature whose `BodyRefs` call identified a copied run.

The event identifies the feature by native class and object ID. It gives the
body SHA-256, the reference order bounds, and the stamp gap.
`handles`, `copies`, `stamps`, and `singles` show the reader's intermediate values.
`found` shows the IDs before the return filter. `inputs` shows the returned IDs
before the caller adds other dependencies.

Each `copied_runs` entry shows the start and exclusive end offsets in the
feature body and the owner selected by the reader. It also shows the raw
offset and ID pairs in the run. `earlier_raw_owners` lists the displayed IDs
that refer to features inside the reader's order window.

The probe keeps up to 64 events and 16 values per list. Use `counts`,
`handle_count`, and `truncated` to identify omitted values. An `incomplete`
flag means the observer could not capture some evidence. An absent section
can mean that no copied run reached the observer or that another reader
revision was used. The observation establishes the reader's choice.
The authored dependency remains unresolved.

## Verification

A fresh Windows Python 3.14 process ran the pinned reader's timeline
function on synthetic buffers. It verified a no-copy control, two copied
runs in one call, raw owner membership, stamps, and the existing Delete Face
fallback trace. It also checked the event and value limits, JSON output, and
equal timeline inputs with and without tracing.
