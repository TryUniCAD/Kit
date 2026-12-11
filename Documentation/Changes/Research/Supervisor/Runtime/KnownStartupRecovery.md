# Known startup retries and bounded ceiling recovery

The host ceiling can retain a successful retry of one exact, independently identified startup crash.
The exemption requires the WER report, its SHA-256, and a linked application-error event.
The event must name the failed process ID and exact process creation time.
The report must identify version `34.4.1.1011`, module `sldappu.dll`, code `0xC0000005`, and offset `0x651a84`.
One later successful lifetime must match the failed manifest and phase.
Repeated failures of that job, unavailable evidence, and unsuccessful retries retain fallback.

Historical drops can receive a separate reviewed reclassification receipt.
The new pointer retains the original history and archives its exact bytes.
It recomputes the effective ceiling with a maximum of three workers.
An unclassified serial incident still requires a predecessor-bound repair receipt.
After repair, twelve consecutive new clean batches permit serial-to-three recovery.
There is no automatic rise to five or seven.
Memory admission and fresh-process controls remain active.

The local audit found five exempt retries among twelve pre-attachment exits across 986 starts.
Seven exits lack sufficient matching evidence and remain non-exempt: `7 / 986`, approximately 0.71%.
Twelve batches are a short operational probation within approximately one cohort, not a statistical qualification.
At that rate, twelve independent starts have about a 91.8% chance of showing no non-exempt exit.
Batches usually contain more starts; independence and a stationary rate are unproven.
The original twelve-exit rate is not the rate of non-exempt failures.

Local Windows Python 3.14 process verification passed eighteen filesystem scenarios.
The copied live schema-three history loaded unchanged.
Its reviewed Run13 retry reclassification produced an effective three-worker ceiling, retaining the original serial incident in history.
Run11 remains counted because its lifetime does not record an unexpected native exit.
No live files, capture jobs, receipts, or counters changed.
Native acceptance, remote CI, configured approval, and merge-group acceptance remain separate gates.

See the [operator procedure](../../../../../re/automation/Operations/CaptureGuard/KnownStartupRecovery.md)
and [evidence gotcha](../../../../Gotchas/Research/Supervisor/Runtime/CrashSignatureNeedsProcessIdentity.md).
