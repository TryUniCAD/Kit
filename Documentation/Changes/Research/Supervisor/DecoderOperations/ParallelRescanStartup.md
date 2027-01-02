# Start parallel rescans together

A newly spawned process could finish two small catalogue jobs before its peer loaded the SDK.
The [failed queue check](https://github.com/TryUniCAD/Kit/actions/runs/52613639410/job/162810776780) reported no qualifying overlap.
Its report did not retain the individual SDK intervals.
The [startup experiment](../../../../Gotchas/Research/Supervisor/DecoderOperations/ParallelRescanStartupSkew.md) reproduced one way to cause this failure.

## Operation

Use the [catalogue command](../../../../Tasks/ResearchCommandLine.md) with its default worker settings.
Each spawned process takes its first job and waits for its peers after loading the SDK.
The barrier counts the smaller of the configured width and the actual group size.
A refused or unaffected first job releases its peers even when it needs no SDK call.
Later jobs use the same pool without another wait.
The group deadline bounds the wait. Expired groups refuse queued jobs.
Serial runs need no barrier.

The timer still starts immediately before `open_document` and ends after the neutral JSON serialization.
The wait contributes no time to that interval.
The supervisor retains its existing memory, CPU, lease and cleanup limits.

## Verification

The [process evidence](../../../../../re/automation/Acceptance/ParallelDecoderStartup/Workload.json) contains the four macOS runs on Python 3.14.6.
Each used the same eight P03 archives, four reported CPUs, two reserved CPUs and four pytest workers.
The measured overlap is the largest intersection of two SDK intervals from different processes.

| Revision                                                                                     | Extra startup delay per pair | SDK processes | Overlapping pairs | Peak overlap |
| -------------------------------------------------------------------------------------------- | ---------------------------: | ------------: | ----------------: | -----------: |
| [Original](https://github.com/TryUniCAD/Kit/commit/e89a6119e0f2d3f9ae6472af4ebe729a031f8f1b) |                         None |             8 |            4 of 4 |   309.733 ms |
| Original                                                                                     |                          1 s |             4 |            0 of 4 |         None |
| [Repair](https://github.com/TryUniCAD/Kit/commit/49733a4f697c0973b2bf5abef95557343f1b6c53)   |                         None |             8 |            4 of 4 |   146.919 ms |
| Repair                                                                                       |                          1 s |             8 |            4 of 4 |    73.518 ms |

Every run retained eight clean exits and the same eight neutral hashes as independent serial reads.
Only the delayed original failed the [unchanged overlap check](../../../../../re/automation/CatalogueReader/ParallelAcceptance.py).
On the repair, all 12 selected process cases passed through the shared shard planner and reporter with no reuse.
They covered the parallel and serial catalogues, [mixed group refusals](../../../../../tests/Research/Inference/RescanGroupTests.py) and eight catalogue snapshot cases.

Separate runner probes used private copies of the input packets.
A missing input and a source outside the assessment each left both valid peers intact.
Two jobs also overlapped with a ceiling of eight.
A 600 ms group deadline with a delayed peer exposed a late second result in the first repair.
The final revision refused the expired group without publishing a result.
These tests establish offline execution only. They do not measure throughput or qualify native CAD output.
