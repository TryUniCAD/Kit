# Batched SOLIDWORKS reader/writer verification on one desktop

The opt-in `solidworks-batch` research command measures independent depth edits to one pinned, generated line-loop blind boss. A resident reader decodes the source for every trial. One SOLIDWORKS instance builds both native references for each trial in the batch. The writer emits a reconstruction and an edited candidate per trial.

Each original opens in an initially empty process. The worker rebuilds, measures, edits each driving parameter, saves it, restores the parameter and records the result. After every editor exits, fresh verifiers open up to four distinct saved files together and retain them through the last observation. Both ends of the batch measure the same known control in separate processes. The coordinator checks file hashes, shape, semantic readback, process identity and independent prism measurements.

A separate, empty SOLIDWORKS instance stays ready for the campaign. Its worker keeps the COM reference alive until the campaign exits. Every measured file still belongs to a separate builder, editor or verifier. The worker limit counts active work instances, so two workers with standby can produce three simultaneous native processes. Use `--no-standby` to measure a desktop that becomes empty between batches of work.

After a worker has written its observations, the coordinator forcibly terminates the specific SOLIDWORKS process it launched and waits for exit. The lifetime record distinguishes deliberate termination, a crash and a timeout. Windows jobs also release the owned native and worker processes if the controller dies. A forced-controller-exit test with Windows processes confirmed the native root and the Python worker interpreter exited while a native breakaway child and an unrelated process survived. The command retries infrastructure failures in a fresh directory, up to three attempts when requested. A semantic mismatch is recorded against the trial. A healthy bracket permits the next batch to run after an incomplete verification. Incomplete attempts are retained and excluded from complete-path latency medians. A failed bracketing control stops the campaign.

## Running a campaign

Use the trusted Windows research checkout with its Python dependencies and a licensed SOLIDWORKS installation. Specify a committed `reconstruction.SLDPRT` or `edited.SLDPRT` alongside its matching writer manifest, a part template, an unused output directory and one depth per trial.

```powershell
kit research --root $checkout encoder-round-trip solidworks-batch `
  --source $candidate --output $output --template $partTemplate `
  --depth-mm 2.37 --depth-mm 3.83 --batch-size 2 --workers 2 --attempts 3
```

The desktop must be available when the campaign acquires the native oracle. The command admits 1–12 trials per batch, 1–6 native workers and up to 128 depths per invocation. A new batch starts when the previous batch finishes. Use `--launch-offset 5` to space process starts at least five seconds apart while measurements overlap. The default spaces starts by twelve seconds. Set the offset to zero to compare simultaneous starts. Increasing worker count applies to independent original or saved-edit observations within a batch.

`BatchResult.json` records trial outcome and latency, shared stage times and total campaign elapsed time. Its `timing_summary` includes the median trial latency, median batch stage durations, amortized time per completed trial and verified trials per hour. Each batch preserves its case-level native verification report, observations, saved edits and process lifetimes. Two trials in one batch share a verification interval. Divide a batch duration by its completed trial count to calculate service time per trial. Use campaign elapsed time and the number of passing trials to calculate verified throughput.

A forced stop qualifies only the requested process disposal policy. Software that requires a normal native exit must use its existing acceptance procedure. An attached generic measurement receipt retains pending native qualification.

See the [saved trimmed-curve readback finding](../../../Gotchas/Research/Workers/SolidWorks/Verification/BatchedSavedTrimmedCurveReadback.md) for a reproduced difference between native and reader results.
