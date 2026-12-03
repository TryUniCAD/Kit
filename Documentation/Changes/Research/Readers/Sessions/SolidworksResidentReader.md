# Resident SOLIDWORKS research reader

SOLIDWORKS feature-decoding sessions now retain one reader process across their sequential chunks. The reader initializes the SDK once at session startup and keeps its imports loaded until standard input closes or the decoder stops. Per-document parsing, validation, serialization and receipts remain separate.

## Usage

The full feature session uses the resident client automatically. Its inventory includes the reader PID, one initialization and the completed request count. It no longer launches a reader for every eight-file chunk or falls back to one process per part. Older trusted checkouts that lack this protocol must be updated. Fusion execution is unchanged.

For a developer-controlled input stream, start:

```sh
kit research --offline --root /path/to/checkout solidworks --session --manifest /path/to/Corpus.json
```

The process emits a ready JSON line with protocol 1, its PID, SDK identity, initialization count and import time. Send one JSON object per line:

```json
{"id":"first","asset_paths":["re/solidworks/examples/.SLDPRT/example.SLDPRT"],"output":"/absolute/path/NewBatch","batch":true}
```

Each response binds the request ID and the same PID. Requests may specify a manifest and configuration. Default batch mode accepts 1–1000 distinct pinned source paths; `batch:false` requires one asset. Outputs must be unused. Native verification is a separate workflow; `--session` requires offline use through the installed launcher. Close input to shut down normally.

## Lifetime and refusal

Requests execute sequentially. Ordinary invalid requests return an error without rebuilding the reader. SDK source, reader-tool or checkout revision changes invalidate the process; it reports a fatal error and requires an explicit restart. Source checks remain before and after each request. Request lines are bounded at 8 MiB. The owned client also enforces response limits and deadlines and closes its child process on exit.

The existing ordinary single and batch commands remain available. No CAD runtime, native writer qualification, portable-completeness flag or decoding grammar changes are introduced.

## Verification

Process integration and revision-bound timing evidence are in progress. This change is owned by task `SolidWorksResidentReader` in [planning links](../../../../Planning/Links.json), with native project synchronization unavailable. Merge-group acceptance remains separate.
