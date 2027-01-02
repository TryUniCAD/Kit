# Trace Delete Face inputs in reader probes

The [reader stop worker](../OfflineReaderStopWorker.md) adds
`neutral.delete_face.events` to an existing strict SDK probe when it sees
a Delete Face input calculation. Use the same investigation command and
look in the per-source JSON under `Probes`. There is no new capture step.

Each event identifies the timeline feature and the returning function.
A typed face event includes its offset within the feature body. Successful
events include the producer and the end offset. A selection or generic
fallback event includes the owner count and up to 16 IDs at return, before
the caller can extend that list. The probe keeps up to 64 events and flags
truncation or incomplete traces. Missing events can mean that the reader
uses another code path. They do not prove that no parents exist.

## Evidence

With reader `4e408c4e`, a private Windows process smoke traced four
exposed delete-patch-face training saves through the strict neutral read.
Three returned owner 37. In the fourth, the typed record at offset 575
ended at 745 with owner 37. A second candidate at 1055 failed. The
selection returned no owners and the generic scan returned 37 and 34.
The measured parent was PatchChamfer alone. The P03 baseline emitted
no face trace. Neither the SDK nor the qualification decision changed.

The [fallback limitation](../../../../../Gotchas/Research/Readers/Working/FaceReferenceFallback.md)
remains open. A trace does not identify a safe parser change or validate a conversion.
