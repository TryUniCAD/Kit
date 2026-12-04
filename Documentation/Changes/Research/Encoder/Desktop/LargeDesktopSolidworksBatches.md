# Large SOLIDWORKS reader/writer batches

The research desktop runner can keep several independently named original parts open in each editing instance. It stages each input under a unique name, checks the opened document path, records the native edit and restore, and leaves all documents open until their owned process is stopped. Fresh verifiers subsequently open groups of saved edits. Each result binds a configuration, source hash, process identity, per-process token and unique case filename. The controller checks that the original editors have exited before it starts this verification phase. A delayed exit pauses admission and keeps the original handle for up to 90 seconds. An unconfirmed exit remains an infrastructure failure.

Native reference builds can run in parallel with the resident reader and independent writer processes. SDK comparisons start as native groups finish and can overlap other groups that are still editing or verifying. A returned comparison binds the exact input bytes and a digest of the rebuilt native observation. Preparation stage durations can overlap. Use `preparation_wall_seconds` to measure the elapsed preparation time.

## Controls and resource use

Use `--batch-size` for trials per wave and `--workers` for the maximum number of working SOLIDWORKS instances. The runner admits up to 64 trials per wave and up to 32 native workers. `--files-per-builder`, `--files-per-editor` and `--files-per-reopen` select 1–32 documents per instance. `--writer-workers` and `--comparison-workers` cap independent SDK work. An omitted pool width allows the runner to size it from ready work and available capacity. Each trial still builds two native controls and generates two writer candidates.

The capacity sampler observes Windows CPU time, available physical RAM and remaining system commit. It reserves 2 GiB of physical memory, 2 GiB of commit headroom and one logical core when deciding whether to start additional work, and estimates each builder, editor and reopen group separately in file-count buckets of 1, 4, 8, 16 and 32. Each starts with a conservative estimate based on group size. After three representative sessions, the runner budgets 125% of the largest recent or active peak for physical memory and commit separately. The native reference save calls share a campaign mutex. Geometry and measurements proceed in parallel. Each retry has a separate admission decision. An observed native sharing violation can retry the identical bytes in a fresh process with a short backoff. A null native reference document or a failed reference save with error 1 and zero warnings retries the entire author group in a new instance and temporarily reduces launch concurrency. Every successful case must still pass the original load, edit, restore and saved-reopen checks.

`DesktopUtilization.jsonl` retains utilization samples during the campaign, and `DesktopUtilization.json` reports the summary and offline pool decisions. The guide for the [desktop batch command](../SolidworksDesktopReaderWriterBatch.md) explains the known single-part workload, the saved-body reader dependency and the distinction between latency and verified throughput.

## Live handoff probe

Run the standalone [handoff probe](../../../../../re/tooling/sw2026/Handoff/ObserveLiveHandoff.py) with the checkout's Python environment on a licensed Windows SOLIDWORKS desktop. Close other SOLIDWORKS instances first. Use a new output directory for each mode.

```powershell
python re/tooling/sw2026/Handoff/ObserveLiveHandoff.py --output .rescratch/LiveHandoffCopy
python re/tooling/sw2026/Handoff/ObserveLiveHandoff.py --output .rescratch/LiveHandoffSamePath --same-path
```

The probe increases the driving depth of the pinned generated blind boss by 10 percent, saves it and keeps the editor alive. The default opens a byte-identical copy in the live verifier. The same-path mode asks SOLIDWORKS to open the editor's saved file read-only at the exact same path. Both modes capture the native open flags and the observed geometry, topology, driving parameters and feature semantics. If the concurrent open succeeds, the probe force-stops the editor, remeasures the verifier's existing document, then stops the verifier and opens the saved bytes in a third process.

The output includes the input and saved-file hashes, owned process lifetimes, measurement records and any native open errors or warnings. Exit code 0 means the concurrent measurement and independent reopen agreed, 2 means setup failed, and 3 means the measured handoff did not complete. The cohort verifier above still checks fresh reopen after all editors exit.

On SOLIDWORKS 2026 build 34.4.1 the editor saved a 9.73 mm boss at 10.703 mm. A second instance opened both the exact saved path and a byte-identical private copy read-only in separate tests. Both opens returned zero errors and warnings while the editor held the document. The receiver rebuilt the part again after the editor was force-stopped. A third process then opened the same bytes and reproduced the measured body, features, parameters, sketch and configuration. Each mode passed on its first attempt. These tests cover this single-document part and a completed save. The batch command retains its post-editor-exit fresh reopen check. See the [native handoff evidence](../../../../../re/automation/Acceptance/DesktopReaderWriter20261204/Handoff.json).
