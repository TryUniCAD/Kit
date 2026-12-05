# Starting native verification when a trial is ready

Use `--preparation-schedule streamed` with the [desktop batch command](../SolidworksDesktopReaderWriterBatch.md) to start measuring ready trials while other trials are still building. The `wave` setting waits until preparation has finished for the entire wave. This option is separate from `--native-schedule`, which controls when fresh verifiers may reopen saved edits relative to unrelated editors.

A trial has two independently authored native references and two generated writer candidates. The producer publishes their four paths and SHA-256 values together after checking the on-disk bytes. Verification can consume a later trial first when its inputs are ready. The report retains the original trial and role order. The same native slot limit, launch spacing, physical-memory and commit reserves apply to every builder, editor and verifier. Reporting distinguishes wall time spent in overlapping stages from confirmed time an author and an editor were both attached and working.

Use the [builder concurrency limit](DesktopBuilderConcurrency.md) to reduce the number of simultaneous author groups when queued builders consume the commit needed by ready editors. Keep the trial list, group sizes and global worker ceiling fixed when measuring the effect of this limit.

The wave has one before/after stock control bracket. Each passing trial also requires all four original measurements, every independent saved-edit reopen, semantic readback, prism measurements and both writer receipts. An integration check using retained files exercised a later trial becoming ready first and a separate trial's rejection under the same healthy bracket. The [group recovery rules](RetainedDesktopVerificationGroups.md) describe the checks when only part of a wave can pass.

## Matched desktop measurements

These samples used the same 24 depths in order, source bytes, six total native slots, 12 files per builder and a three-second launch offset. Each ran alone on the desktop, with one source decode and 23 cache hits. The streamed runs also captured the recovery ledger. Streamed verification time includes the preparation that took place inside the stock control bracket. The rate uses whole campaign wall time.

| Preparation and native grouping | Passed | Shared verification (s) | Median trial total (s) | Whole campaign (s) | Verified trials/h | Attached builder/editor overlap (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Full wave, 8 files per editor and verifier | 24/24 | 620.6 | 738.6 | 760.6 | 113.6 | 0.0 |
| Streamed, 6 builder slots, 8/8 files per editor/verifier | 24/24 | 640.0 | 650.5 | 666.8 | 129.6 | 0.0 |
| Streamed, 1 builder slot, 12/16 files per editor/verifier | 24/24 | 559.8 | 569.9 | 584.8 | 147.7 | 68.8 |

Streamed, 6 builder slots, 8/8 files per editor/verifier. Preparation and verification were in flight together for 95.1 seconds. The first and last trial became ready 47.1 seconds apart. Sampling observed positive CPU for both attached roles for 0.0 seconds. The campaign sealed both writer outputs and attachments for 24 trials.

Streamed, 1 builder slot, 12/16 files per editor/verifier. Preparation and verification were in flight together for 254.3 seconds. The first and last trial became ready 219.8 seconds apart. Sampling observed positive CPU for both attached roles for 70.6 seconds. The campaign sealed both writer outputs and attachments for 24 trials.

[Streamed campaign evidence](../../../../../re/automation/Acceptance/DesktopReaderWriter20261204/Streaming.json) · [Builder limit evidence](../../../../../re/automation/Acceptance/DesktopReaderWriter20261204/BuilderSlots.json)

## Fastest fully verified sample

The single-builder sample recorded the highest completed rate in this desktop series, 147.7 verified trials per hour. Use the same input and cyclic sequence of ten measured depths to reproduce these settings.

```text
--batch-size 24 --workers 6 --builder-workers 1 --files-per-builder 12 --files-per-editor 12 --files-per-reopen 16 --launch-offset 3 --writer-workers 24 --comparison-workers 32 --attempts 3 --native-schedule phased --preparation-schedule streamed --source-cache on --record-recovery
```

The rate comes from one completed 24-trial campaign with this configuration.
