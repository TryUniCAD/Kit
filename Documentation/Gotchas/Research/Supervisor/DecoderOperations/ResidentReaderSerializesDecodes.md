# Resident catalogue decoding is serialized

## Expectation

Increasing the offline worker ceiling can appear sufficient to run that many SOLIDWORKS decodes concurrently.

## Observed behavior

`CatalogueReader.Service` owns one `SolidworksReadClient` and serves resident requests sequentially.
That client also uses a single-worker executor.
Multiple supervised decode jobs can therefore wait on the same reader rather than perform independent decodes.

The inspected maximum-worker restart admitted more jobs and settled two capture batches plus sixteen decode jobs.
Its terminal catalogue report retained unresolved decoding coverage in four selected feature areas.
The final supervisor admission allowed eighteen sessions, with zero jobs running and no queued jobs.
Spare memory at that point did not indicate a worker ceiling failure.

## Implication

Worker ceilings do not establish decoder parallelism or guarantee full CPU and memory utilization.
Multi-worker runs now use independent supervised decoder processes by default.
Explicit single-worker runs retain the serialized resident reader.
See [parallel decoding](../../../../Changes/Research/Supervisor/DecoderOperations/ParallelDecoderDefault.md) for measured process evidence.
The supervisor admits work from CPU and memory observations; GPU utilization is not an admission signal.

See [maximum worker defaults](../../../../Changes/Research/Supervisor/DecoderOperations/MaximumWorkerDefaults.md).
