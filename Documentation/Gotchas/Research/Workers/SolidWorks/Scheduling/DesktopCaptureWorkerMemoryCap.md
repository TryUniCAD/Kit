# The outer capture worker also limits owned native memory

## Expectation

Parallel catalogue launches admitted within live physical-memory and commit headroom should remain within the supervisor's worker budget.

## Observed behavior

The existing native runner registry assigns an 8192 MiB maximum to the capture worker's entire owned process group. That bound was sized for serialized legacy captures. Retaining several owned desktop instances can exceed it even when the desktop monitor still preserves its 2 GiB physical/commit reserve. This was identified from `AddSolidRunners.py` and the recorded supervisor memory limit; no out-of-memory termination is claimed from the functional samples.

## Workaround

For desktop capture on Windows, set the outer process-group ceiling from measured installed physical memory while preserving live admission and its reserve. Keep the legacy 8192 MiB bound for ordinary capture. The ceiling is an upper enforcement limit, not a reservation or an instruction to consume that memory. Check both the runner budget and the utilization timeline when diagnosing a killed parallel capture.
