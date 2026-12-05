# Large SOLIDWORKS reader/writer batches

The research desktop runner can keep several independently named original parts open in each editing instance. It stages each input under a unique name, checks the opened document path, records the native edit and restore, and leaves all documents open until their owned process is stopped. Fresh verifiers subsequently open groups of saved edits. Each result binds a configuration, source hash, process identity, per-process token and unique case filename. Each fresh verifier waits for confirmed exit of the editor that saved each of its files. The [staggered schedule](StaggeredDesktopVerification.md) can then reopen those files while unrelated editors still work. The phased schedule waits for every editor in the wave. A delayed exit pauses admission and keeps the original handle for up to 90 seconds. An unconfirmed exit remains an infrastructure failure.

Native reference builds can run in parallel with the resident reader and independent writer processes. SDK comparisons start as native groups finish and can overlap other groups that are still editing or verifying. A returned comparison binds the exact input bytes and a digest of the rebuilt native observation. Once native verification finishes, independent trial directories can finalize their geometry checks and paired receipts in parallel within the observed offline capacity. The report retains the actual completion time for each trial and orders its rows by trial ID. Preparation stage durations can overlap. Use `preparation_wall_seconds` to measure the elapsed preparation time.

## Controls and resource use

Use `--batch-size` for trials per wave and `--workers` for the maximum number of working SOLIDWORKS instances. The runner admits up to 64 trials per wave and up to 32 native workers. `--files-per-builder`, `--files-per-editor` and `--files-per-reopen` select 1–32 documents per instance. `--writer-workers` and `--comparison-workers` cap independent SDK work. An omitted pool width allows the runner to size it from ready work and available capacity. Each trial still builds two native controls and generates two writer candidates.

The capacity sampler observes Windows CPU time, available physical RAM and remaining system commit. It reserves 2 GiB of physical memory, 2 GiB of commit headroom and one logical core when deciding whether to start additional work, and estimates each builder, editor and reopen group separately in file-count buckets of 1, 4, 8, 16 and 32. Cold estimates budget physical working set and commit separately. A multi-file editor or verifier reserves 2 GiB of commit plus 128 MiB per file at the top of its bucket. For example, a 12-file editor starts at 2.5 GiB physical and 4 GiB commit. A multi-file builder reserves an additional 128 MiB of commit. A single-file group and the standby instance start at 2 GiB for each budget. After three representative sessions, the runner budgets 125% of the largest recent or active peak for physical memory and commit separately. The native reference and candidate edit saves share one campaign mutex. Geometry, opens and measurements proceed in parallel. Each desktop candidate edit save records its API flags and mutex wait and call durations. A failed edit save retains its original error if restoring the parameter also fails. Each retry has a separate admission decision. An observed native sharing violation can retry the identical bytes in a fresh process with a short backoff. A null native reference document or a failed reference save with error 1 and zero warnings retries the entire author group in a new instance and temporarily reduces launch concurrency. A fresh reopen that returns no document with zero load errors and warnings can retry the identical saved bytes and configuration in a new owned process. That condition or repeated process registration timeouts reduce the temporary launch ceiling relative to the number of admitted sessions. Every successful case must still pass the original load, edit, restore and saved-reopen checks.

`DesktopUtilization.jsonl` retains utilization samples during the campaign, and `DesktopUtilization.json` reports the summary and offline pool decisions. The guide for the [desktop batch command](../SolidworksDesktopReaderWriterBatch.md) explains the known single-part workload, the saved-body reader dependency and the distinction between latency and verified throughput.

At most two new native processes can be waiting for their first COM attachment at once. The worker must identify the launched PID and its per-run token and observe an empty document list before another startup slot opens. Attached processes continue working within the resource ceiling. Failed opens retain the flags and source hash.

## Live handoff probe

Run the standalone [handoff probe](../../../../../re/tooling/sw2026/Handoff/ObserveLiveHandoff.py) with the checkout's Python environment on a licensed Windows SOLIDWORKS desktop. Close other SOLIDWORKS instances first. Use a new output directory for each mode.

```powershell
python re/tooling/sw2026/Handoff/ObserveLiveHandoff.py --output .rescratch/LiveHandoffCopy
python re/tooling/sw2026/Handoff/ObserveLiveHandoff.py --output .rescratch/LiveHandoffSamePath --same-path
```

The probe increases the driving depth of the pinned generated blind boss by 10 percent, saves it and keeps the editor alive. The default opens a byte-identical copy in the live verifier. The same-path mode asks SOLIDWORKS to open the editor's saved file read-only at the exact same path. Both modes capture the native open flags and the observed geometry, topology, driving parameters and feature semantics. If the concurrent open succeeds, the probe force-stops the editor, remeasures the verifier's existing document, then stops the verifier and opens the saved bytes in a third process.

The output includes the input and saved-file hashes, owned process lifetimes, measurement records and any native open errors or warnings. Exit code 0 means the concurrent measurement and independent reopen agreed, 2 means setup failed, and 3 means the measured handoff did not complete. The cohort verifier above still checks fresh reopen after all editors exit.

On SOLIDWORKS 2026 build 34.4.1 the editor saved a 9.73 mm boss at 10.703 mm. A second instance opened both the exact saved path and a byte-identical private copy read-only in separate tests. Both opens returned zero errors and warnings while the editor held the document. The receiver rebuilt the part again after the editor was force-stopped. A third process then opened the same bytes and reproduced the measured body, features, parameters, sketch and configuration. Each mode passed on its first attempt. These tests cover this single-document part and a completed save. The batch command retains its post-editor-exit fresh reopen check. See the [native handoff evidence](../../../../../re/automation/Acceptance/DesktopReaderWriter20261204/Handoff.json).

## Measured desktop throughput

All configurations ran separately on one Windows desktop with 20 logical processors and 31.9 GiB of physical RAM. Fully verified throughput counts trials with successful native reference builds, exact source and saved-edit comparisons, independent geometry checks and paired writer receipts. Startup, retries and shutdown are included in campaign wall time.

| Configuration | Verified trials | Campaign seconds | Verified trials/hour | Median CPU | Peak CPU | Median RAM used | Peak RAM used | Measured seconds ≥90% CPU or RAM |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Four working instances | 10/10 | 564.1 | 63.8 | 26.9% | 72.2% | 50.4% | 51.9% | 0.0 |
| Six, grouped editors | 3/10 | 412.5 | 26.2 | 31.0% | 88.0% | 53.9% | 60.6% | 0.0 |
| 48 trials, three files per builder | 0/48 | 358.7 | 0.0 | 30.5% | 91.0% | 51.2% | 53.1% | 2.0 |
| 48 trials, shared memory estimate | 0/48 | 1108.4 | 0.0 | 17.7% | 93.8% | 52.3% | 59.0% | 11.1 |
| 48 trials, per-operation estimate | 0/48 | 1148.0 | 0.0 | 21.6% | 92.4% | 56.8% | 67.3% | 5.1 |
| Final ten matched trials | 10/10 | 346.3 | 104.0 | 22.7% | 78.0% | 56.5% | 63.0% | 0.0 |
| 24 trials, parallel receipt checks | 24/24 | 631.7 | 136.8 | 20.4% | 98.8% | 58.5% | 61.6% | 15.2 |
| 64 trials, 16 files per instance | 0/64 | 1393.0 | 0.0 | 17.6% | 99.9% | 58.5% | 64.1% | 30.3 |

Each 48-trial workload repeated the same ten depths in sequence, building new files and new native reference parts for every trial. A single wave shares its verification interval across all trials. Dividing by 48 measures amortized service time. A median over that wave cannot describe variability across 48 independent verification runs.

| Fully passing configuration | Shared verification seconds | Median trial total seconds | Verification seconds per trial | Campaign seconds per trial |
| --- | ---: | ---: | ---: | ---: |
| Four working instances | 473.5 | 552.2 | 47.4 | 56.4 |
| Final ten matched trials | 247.6 | 319.3 | 24.8 | 34.6 |
| 24 trials, parallel receipt checks | 517.5 | 614.0 | 21.6 | 26.3 |

The six-runner campaign passed all 40 native and readback comparisons. A monitoring call interrupted in-process receipt replay, leaving three completed trials. Fresh-process replay of the retained evidence later produced all ten pairs of receipts. The first 48-trial campaign stopped during authoring. Its failed native reference saves and null document creation remain recorded. See the [capacity measurements and native evidence](../../../../../re/automation/Acceptance/DesktopReaderWriter20261204/Capacity.json), the [writer replay finding](../../../../Gotchas/Research/Workers/SolidWorks/Verification/DesktopMonitorWriterReplay.md) and the [reference save finding](../../../../Gotchas/Research/Workers/SolidWorks/Verification/ConcurrentNativeReferenceSave.md).

The matched campaign verified ten trials in 346.278 seconds. Its six-worker ceiling admitted three simultaneous working SOLIDWORKS instances plus standby. Each builder held up to five documents and each editor or fresh verifier held up to seven. The run started processes at least three seconds apart, allowed up to eight SDK writers and used adaptive comparison workers. Forty original cases, forty fresh saved-edit reopens and all twenty writer receipts passed on the matched SDK. All owned native sessions stopped without a retry. The lowest observed free physical memory was 11.82 GiB and the lowest available system commit was 2.54 GiB.

To reproduce that workload, pass the ten reference depths from the [serial trial timings](../../../../../re/automation/Acceptance/DesktopReaderWriter20261204/Timings.json) to the batch command with the following options.

```text
--batch-size 10 --workers 6 --files-per-builder 5 --files-per-editor 7 --files-per-reopen 7 --writer-workers 8 --comparison-workers 32 --launch-offset 3 --attempts 3
```

The 48-trial workload with a shared estimate stopped when one completed editor did not have a confirmed exit. The version with per-operation estimates reached 12 simultaneous working instances and completed all 192 original edits. It proved 132 fresh saved-edit reopens in the timed run. Windows committed memory reached 98.42% while physical RAM peaked at 67.25%. A zero-error null open and multiple COM registration failures interrupted that campaign. The final matched run used the startup guard and larger initial commit budgets. Windows retained its system-managed paging file throughout. The benchmark SDK matches the full Git tree for `src` on main at `734bdc6c3` (`423bd396dba62d36dbc93e7830b166209ac0d1ea`).

A separate repair run reopened the remaining 60 saved edits in 15 fresh groups, using two workers and four documents per group. It took 270.486 seconds, passed both stock controls and needed zero retries. An independent offline audit then passed all 48 trials in 32.177 seconds. It checked the 192 original cases, 192 saved reopens, 96 byte-reproduced writer outputs and independent geometry against four stock controls. The original timed campaign retains its failed result. See the [supplemental verification and audit](../../../../../re/automation/Acceptance/DesktopReaderWriter20261204/Recovery.json).

The 24-trial campaign completed 24 verified trials in 631.672 seconds. Peak concurrency was 6 working instances plus standby. It retained at least 12.24 GiB of physical RAM and 4.26 GiB of commit. CPU or physical RAM reached 90% for 15.2 measured seconds. All 48 builds, 96 original cases, 96 fresh reopens and 48 paired-role writer receipts passed. Preparation took 88.9 seconds with 88.7 for the native builds, 63.5 for reading and 23.7 for writing and staging. Verification took 517.5 seconds for the wave. Final geometry and receipt checks used 16 workers and took 12.1 seconds.

The 24-trial wave used six working slots, 12 files per builder, eight per editor or reopen group, a three-second launch offset, up to 24 writers and up to 32 comparison workers. The ten reference depths repeat in their original order.

On the same ten retained trials, receipt finalization took 39.474 seconds with one worker and 5.494 seconds with ten. All clean receipts and attachments were byte-identical. In a separate replay with a corrupted fourth trial, the other nine passed and the corrupted trial published zero receipts. These timings cover finalization alone.

The 64-trial wave used a 16-worker ceiling, 16 files per native group, up to 32 writers and comparison workers, and a three-second launch offset. It completed 0/64 trials in 1393.011 seconds (0.0 verified trials per hour). There were up to 9 simultaneous working instances plus standby. CPU reached 99.9% with a median of 17.6%. Physical RAM reached 64.1% and Windows commit reached 87.7%. Available physical RAM and commit stayed at or above 11.46 and 4.17 GiB respectively. The desktop spent 30.3 seconds at or above 90% CPU or physical RAM. An independent audit matched 224 fresh files to their editor exits and saved bytes. Two groups stopped on a repair-required native load error, which left the timed batch incomplete. See the [repair flag and exact inputs](../../../../Gotchas/Research/Workers/SolidWorks/Verification/FreshReopenRepairFlag.md).
