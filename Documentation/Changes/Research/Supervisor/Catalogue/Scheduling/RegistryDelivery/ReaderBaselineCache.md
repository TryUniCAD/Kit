# Reader repair baseline cache

The Windows repair dispatcher reuses verified baseline results for the same
reader and frozen inputs during one dispatcher run. Parameter entries bind the
reader revision, replay code, Python environment, native suffix and file digest.
Stage entries also bind the owner revision, plan, capture receipts and archive
digests. The replay verifies every frozen native file before using cached results.

Replay misses use one to three processes, based on host memory and CPU affinity.
Admission still requires 6 GiB of free physical memory. Replay output has a
stable order. Candidate replay runs all checks in a fresh process.

The cache uses authenticated entries and SQLite transactions in
`Repairs/ReaderBaselineCache.sqlite3`. Its database limit is 64 MiB, plus
SQLite transaction files. A missing, altered or truncated entry runs again.
Process failure results run again. A new dispatcher starts with a new key.
An unavailable database leaves replay available.

Deploy the dispatcher checkout with `RepairDispatch.py`, `RepairBaseline.py`
and `RepairReader.py` from the same revision. Restart the dispatcher between
attempts with the existing arguments. Keep registry repair state outside agent
worktrees. Read the next baseline line in `Dispatch.log` for freeze time,
replay time, cache hits and the worker limit.

## Verification

The retained attempt took 27m 37s from admission to model start. Its snapshot
was ready after 8m 57s. Baseline replay then took 18m 39s.

A copied frozen subset contained 72 native files and ten stages. The serial
baseline took 32.68s, including 19.02s for native parameter replay. The cold
cached replay took 26.77s. A warm replay took 9.45s with 82 of 82 hits.
All three produced byte-identical JSON. A modified payload and a truncated
payload produced two misses and were replaced. Concurrent replays with
separate dispatcher keys produced identical output from the same database.
A second snapshot directory also gave 82 hits and byte-identical output.

The benchmark used no reserved parts or vendor runtime. A full-size timing
remains open because the entire registry can include excluded inputs.
