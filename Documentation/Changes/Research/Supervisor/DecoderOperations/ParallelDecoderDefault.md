# Parallel decoding by default

Task `A08b-ParallelDecoder` removes the shared resident-reader bottleneck from concurrent SOLIDWORKS catalogue runs.

When a decoder pool permits multiple sessions, each supervised worker executes the SDK in its own process.
The existing supervisor admits work using CPU, memory, adaptive capacity and controller slots.
Memory belongs to each supervised process group rather than an extra shared-reader reservation.
Runtime registry copies initially reserve each decoder's full memory limit before learning measured process peaks.
Saved supervisor and registry files retain their original bytes.
Worker shutdown, deadlines, cancellation and result acceptance retain their existing supervisor ownership.

Compatible rescans dispatch concurrently through spawned child processes inside their supervised group.
Group width respects the requested worker ceiling, CPU headroom, memory headroom and the existing eight-member bound.
Each group reserves one CPU slot and a full decoder memory budget per member.
Its descendants share the existing owned process group and aggregate memory limit.
This amortizes serial controller dispatch without forwarding SDK work to one shared reader.
An explicit `--workers 1` retains the shared resident reader and grouped small rescans.
Native application capture ownership and qualification requirements are unchanged.
Paused runs retain their saved worker ceilings and grouping settings.

`SolidworksReaderPool.json` records independent-worker mode and the configured ceiling.
`decoder_execution` records the process identifier and monotonic interval around actual SDK work.
These intervals establish execution overlap; they do not establish native or semantic qualification.

See the [command guide](../../../../Tasks/ResearchCommandLine.md) and
[parallel worker grouping gotcha](../../../../Gotchas/Research/Supervisor/DecoderOperations/ParallelWorkersAndGroups.md).

## Verification

The existing serial catalogue acceptance now explicitly requests one worker.
The shared complete suite includes `tests/CliResearch/ReaderSession/ParallelTests.py`.
Its process scenario uses the installed command with no worker override and the registered P03 scope.
It requires distinct SDK process identifiers, overlapping decode intervals, serial-equivalent neutral hashes and clean current-claim exit receipts.
The scenario also checks the default ceiling, parallel member reservations and absence of a shared reader.
Grouped and independent rescans validate their own execution measurements before comparing decoded records, because [process identifiers and intervals differ across runs](../../../../Gotchas/Research/Supervisor/DecoderOperations/DecoderExecutionMetadata.md).
The blocked-progress scenario explicitly selects one worker to retain its resident-reader reservation and queued-attempt checks under the parallel default. Its real catalogue process passed locally on Windows with those checks unchanged.
The grouped rescan process scenario passed locally on Windows with a 30-second fixture lease. Its first run with the unchanged three-second lease retried healthy jobs before reaching this comparison; the committed fixture retains its original lease and assertions.

The installed workload ran on `c39635e378e1032fdfaabdfc050915355a8b9fc5`, with Python 3.14.6 and locked NumPy 2.4.6.
All eight registered P03 rescans completed in eight distinct SDK processes.
Actual SDK intervals reached eight simultaneous decodes, with a maximum pair overlap of 304,789,100 nanoseconds.
All eight neutral hashes matched independent serial SDK reads.
All eight controller exits were clean, without stale receipts or orphaned workers.
The [sanitized workload receipt](../../../../../re/automation/Acceptance/ParallelDecoderDefault/Workload.json) retains intervals, source hashes and implementation hashes.
The command omitted `--workers` and explicitly used `--reserved-memory-mib 0`.
The registered decode scope completed.
Automatic native verification refused to start a fresh control because another SOLIDWORKS session was open.
That invalid native batch kept the programme incomplete; the existing application session was preserved.

An earlier capture-only interpreter lacked NumPy; [the runtime gotcha](../../../../Gotchas/Research/Supervisor/Runtime/InferenceWorkerNeedsNumpy.md) records the correction.
Formatting, syntax and planning checks passed.
The shared complete-suite execution, current-head CI and actual configured approval remain pending.
This process evidence does not establish vendor acceptance, portable semantics or broad throughput improvement.
