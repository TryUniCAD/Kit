# Maximum worker defaults

Task `A08b-MaxWorkerDefaults` removes fixed programme ceilings that underused available host resources.

Catalogue runs retain their maximum ceiling of 64 offline workers.
The catalogue measurement command now uses the same default instead of 18.
Desktop round-trip batches default to 32 native, writer and comparison workers, including small batches.
Builder workers inherit the native ceiling.
The programme wrapper no longer inserts six native workers, one builder or 24 writers.

Explicit worker options still override defaults, including the `--option=value` spelling.
Resource admission, adaptive backoff, queued work and application ownership can reduce actual concurrency.
The shared resident SOLIDWORKS reader still serves decode requests sequentially.
Maximum worker ceilings do not make resident decoding parallel or guarantee full resource utilization.
Existing plans retain their saved settings when resumed.
The change does not restart an active run or change its pinned revision.

See the [command guide](../../../../Tasks/ResearchCommandLine.md) and
[explicit launcher limits](../../../../Gotchas/Research/Supervisor/DecoderOperations/ExplicitWorkerOverrides.md).
See also [resident decoder serialization](../../../../Gotchas/Research/Supervisor/DecoderOperations/ResidentReaderSerializesDecodes.md).

## Verification

The installed-command compatibility cases in `tests/CliResearch/Defaults/WorkerDefaultsTests.py`
exercise the actual programme and an independent argument receiver in a separate process.
They cover default forwarding and both spellings of explicit worker overrides without a CAD application.
Execution remains pending remote CI at publication.
No throughput improvement, native acceptance or conversion qualification is claimed.
