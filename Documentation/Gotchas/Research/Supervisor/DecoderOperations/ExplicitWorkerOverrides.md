# Explicit worker options survive default changes

## Expectation

Changing a worker default can appear sufficient to increase concurrency in an existing run.

## Observed behavior

The inspected `FractionalControls09` command explicitly supplied `--workers 1`.
Its supervisor snapshot reported `configured` as the limiting factor for inference.
The programme previously inserted smaller ceilings for desktop round-trip work even when callers omitted worker options.

Explicit command options and saved run configurations take precedence over new defaults.
A capacity ceiling is also distinct from actual concurrency admitted by the resource scheduler.

## Workaround

Omit worker options for maximum automatic ceilings when starting a new run.
Remove an unwanted worker cap from the caller or saved preset.
Preserve an active run's revision and receipts; changing source defaults does not reconfigure its processes.
Inspect `limiting_factors` and `upward_blocked_reason` before attributing spare resources to a memory cap.

See [maximum worker defaults](../../../../Changes/Research/Supervisor/DecoderOperations/MaximumWorkerDefaults.md).
