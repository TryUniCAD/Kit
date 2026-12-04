# Staggering SOLIDWORKS editors and fresh verifiers

The desktop reader/writer can start a fresh verifier as soon as the editor that saved its input has exited. Other editors may still be saving independent parts. Each verifier opens a case-specific staged file in an initially empty, separately owned SOLIDWORKS instance. The saved bytes, configuration, original editor identity and confirmed exit time bind that reopen to its case. A delayed or unconfirmed process exit continues to block new launches.

Use `--native-schedule staggered` or `--native-schedule phased` with the [desktop batch command](../SolidworksDesktopReaderWriterBatch.md). The default phased schedule drains all editors before admitting fresh verifiers. Both schedules use the same CPU, physical memory and Windows commit reserve, launch spacing, native worker ceiling and before/after controls. Independent SDK comparisons can run alongside either native operation.

Measure throughput from fully verified trials divided by the entire campaign wall time, including preparation, startup, retries, checks and shutdown. Multiply by 3,600 to express the sample in trials per hour. Native session counts and utilization help explain differences. Rerunning the same depths and group sizes with the alternate schedule isolates the scheduling change. These measurements apply to the generated single-part workload on the tested desktop.

## Measured desktop samples

All rows used 24 trials with identical depth order and source bytes, 12 files per builder, up to 24 offline writers and up to 32 comparison workers. The tests ran in series on the same desktop. Each passing row includes 48 independent native references, 48 writer outputs, 96 original cases and 96 fresh saved-file reopens.

| Schedule | Worker ceiling | Files per editor / verifier | Offset (s) | Passed | Wall time (s) | Verified trials/h | Shared verification (s) | Median trial total (s) | Confirmed editor/verifier overlap (s) | Peak working processes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Phased | 6 | 8 / 8 | 3.0 | 24/24 | 631.7 | 136.8 | 517.5 | 614.0 | 0.0 | 6 |
| Staggered | 6 | 8 / 8 | 3.0 | 24/24 | 640.6 | 134.9 | 503.4 | 626.0 | 309.6 | 4 |
| Staggered | 12 | 8 / 4 | 2.0 | 24/24 | 731.9 | 118.0 | 614.2 | 713.8 | 354.1 | 8 |

Of these three schedules, the fastest fully passing sample used the phased schedule at 136.8 verified trials per hour. This rate is extrapolated from 631.7 seconds. Reproduce the sample with the ten measured depths repeated up to 24 trials and the following options.

```text
--batch-size 24 --workers 6 --files-per-builder 12 --files-per-editor 8 --files-per-reopen 8 --launch-offset 3 --writer-workers 24 --comparison-workers 32 --attempts 3 --native-schedule phased --source-cache off
```

The overlap column measures intersections between authenticated editor and verifier working intervals from attachment to publication of the native observation. The audit checks each verifier against its own editor’s confirmed exit, source hash, saved path, configuration and observed geometry. The [matched schedule evidence](../../../../../re/automation/Acceptance/DesktopReaderWriter20261204/Staggered.json) includes utilization, retries and final receipt timing.

The [streamed preparation comparison](StreamedDesktopPreparation.md#matched-desktop-measurements) also varies builder concurrency and group sizes.
