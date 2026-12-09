# Worker limits do not establish decoder parallelism

## Expectation

A large worker ceiling can appear sufficient to use independent SDK decoders concurrently.

## Observed behavior

The previous catalogue service forwarded all SOLIDWORKS requests into one resident reader.
Its service loop and client executor processed one request at a time.
Separately, a small rescan scope could fit into one serial group even when several worker slots were available.

## Current behavior

Multi-worker catalogue runs execute SDK decoding inside independent supervised workers by default.
New multi-worker catalogue configurations submit individual rescans.
Explicit single-worker runs retain the shared reader and grouped rescan behavior.
Saved configurations retain their original grouping settings.

Inspect `decoder_execution` in accepted records for distinct process identifiers and overlapping actual SDK intervals.
Supervisor start timestamps include preparation and waiting, so they cannot prove simultaneous decoding.
Available work, resource admission and dependencies still bound actual concurrency.

See [parallel decoding by default](../../../Changes/Research/Supervisor/ParallelDecoderDefault.md).
