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
{
  "id": "first",
  "asset_paths": ["re/solidworks/examples/.SLDPRT/example.SLDPRT"],
  "output": "/absolute/path/NewBatch",
  "batch": true
}
```

Each response binds the request ID and the same PID. Requests may specify a manifest and configuration. Default batch mode accepts 1 to 1000 distinct pinned source paths; `batch:false` requires one asset. Outputs must be unused. Native verification is a separate workflow; `--session` requires offline use through the installed launcher. Close input to shut down normally.

## Lifetime and refusal

Requests execute sequentially. Ordinary invalid requests return an error without rebuilding the reader. SDK Python source, JSON format-data, reader-tool or checkout revision changes invalidate the process; it reports a fatal error and requires an explicit restart. Source checks remain before and after each request. Request lines are bounded at 8 MiB. The owned client enforces response limits, bounds both request writes and response reads, and closes its child process on exit. A blocked request write kills the owned process before closing its streams so cleanup cannot wait on the blocked writer lock. See [the blocked pipe gotcha](../../../../Gotchas/Research/Supervisor/BlockedReaderPipe.md). On Windows it uses the existing job-object process owner, including virtual-environment redirector descendants, and needs the locked pywin32 development extra. See [the launcher identity gotcha](../../../../Gotchas/Research/Supervisor/WindowsVenvLaunchers.md).

The existing ordinary single and batch commands remain available. No CAD runtime, native writer qualification, portable-completeness flag or decoding grammar changes are introduced.

## Verification

Five installed Windows CLI process cases passed for a reused PID and initialization across good/error/good requests, ordinary output parity, clean EOF, oversized input and fatal SDK/tool/HEAD drift in private clones. A separate owned-client run completed the original ten cases in sequential 8+2 requests, with one reader PID, one initialization and all ten document hashes equal to ordinary decoding. It measured 2.8624117 seconds of SDK initialization and 9.5263849 seconds for the complete two-request lifetime, including startup, custody checks and shutdown. All 18 distinct resident and existing compatibility process outcomes pass across the retained runs. The first broader local attempt found the licensed native API where three legacy cases expected unavailability; all ten compatibility cases subsequently passed unchanged in a separate runtime without pythoncom. JSON format-data drift also passes its focused fatal-invalidation case. A final same-client reentry and shutdown rerun is recorded separately. Hosted current-head CI and configured review remain required. This change is owned by task `SolidWorksResidentReader` in [planning links](../../../../Planning/Links.json), with native project synchronization unavailable. Merge-group acceptance remains separate.

[Ten-case lifecycle evidence](../../../../../re/automation/Acceptance/ResidentReader20261203/LifetimeTen.json) records the same interpreter PID across both requests, the distinct Windows launcher PID, normal exit, input/output hashes and exact tool hashes.

[Process outcomes and original environment mismatch](../../../../../re/automation/Acceptance/ResidentReader20261203/ProcessResults.json). The owned client also rejects reentry so one client object cannot accidentally start a second reader.

The blocked-write process check started a real endpoint that published readiness but never read stdin. A 2 MiB request exceeded pipe capacity; the 0.5 second deadline killed the owned process and completed cleanup in 0.525 seconds. Normal and interrupted session checks remain part of the complete process suite.

## Conflict repair on 4 December 2026

Integrated main `8c1b6e8c5aee5a0190730d8507cdb34f1739e17b`, preserving both planning histories and the original bounded implementation. Refreshed the live PR inventory and regenerated all planning views from the combined sources. The UTF-8 generation and deterministic freshness check passed. Native project Status, Agent, Runner and delivery were synchronized and read back. No local tests or fresh CAD qualification were run for this planning repair. Current-head remote CI and configured review remain required; merge-group acceptance is deferred pending an administrator merge request.

The first repaired revision exposed the existing 160,000-byte complete-source review limit: its combined planning input exceeded that limit and the real reviewer compatibility process rejected incomplete input. [Complete historical observations](../../../../../re/automation/Acceptance/ResidentReader20261203/PlanningHistory.json) now retain the unchanged integration object from main, with an explicit link from the task register. The regenerated source fits the existing limit, including the process fixture serialization. The generator, source limit, compatibility assertions and CI gates are unchanged. Fresh hosted process verification remains required.
