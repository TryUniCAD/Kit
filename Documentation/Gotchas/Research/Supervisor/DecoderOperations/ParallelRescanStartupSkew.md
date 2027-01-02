# A fast rescan process can take both jobs

## Expectation

A group with two independent processes should overlap two small SDK reads.

## Observation

The [queue run](https://github.com/TryUniCAD/Kit/actions/runs/52613639410/job/162810776780) failed the overlap check on a four-CPU runner.
The hosted report lacks the per-process timing file, so the exact scheduling sequence is unknown.
In a controlled local run, the first process began both reads while its peer was still starting.
All eight hashes matched, but no two processes decoded at the same time.

## Reproduction and correction

Use the [installed CLI process case](../../../../../tests/CliResearch/ReaderSession/ParallelTests.py) with matching CLI and research checkouts.
Set `PYTHON_CPU_COUNT=4` and use four pytest workers.
Keep the existing two-CPU reserve, default worker ceiling and private native API directory.
For the delayed run only, use a disposable Python environment.
At interpreter startup, identify pool children by `--multiprocessing-fork` and the private `KIT_SESSION` group manifest.
Use an exclusive marker per session to let the first child start immediately.
Delay the second child for one second before it imports the worker.
Keep the worker, SDK, timers and assertions unchanged.
Repeat with a fresh store and the unmodified interpreter.

Use the [recorded intervals](../../../../../re/automation/Acceptance/ParallelDecoderStartup/Workload.json) to check the process IDs and calculate the overlap.
The [repair](../../../../Changes/Research/Supervisor/DecoderOperations/ParallelRescanStartup.md) coordinates the first job in each process before measurement.
A worker count or an overlap between supervisor lifetimes cannot establish simultaneous SDK work.
