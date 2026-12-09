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

See the [command guide](../../../Tasks/ResearchCommandLine.md) and
[parallel worker grouping gotcha](../../../Gotchas/Research/Supervisor/ParallelWorkersAndGroups.md).

## Verification

The existing serial catalogue acceptance now explicitly requests one worker.
The shared complete suite includes `tests/CliResearch/ReaderSession/ParallelTests.py`.
Its process scenario uses the installed command with no worker override and the registered P03 scope.
It requires distinct SDK process identifiers, overlapping decode intervals, serial-equivalent neutral hashes and clean current-claim exit receipts.
The scenario also checks the default ceiling, parallel member reservations and absence of a shared reader.

Formatting, syntax and planning verification are recorded before publication.
The actual workload result and remote revision-bound evidence remain pending.
No throughput improvement, vendor acceptance or conversion qualification is claimed from configuration alone.
