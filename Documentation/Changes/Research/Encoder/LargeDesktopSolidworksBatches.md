# Large SOLIDWORKS reader/writer batches

The research desktop runner can keep several independently named original parts open in each editing instance. It stages each input under a unique name, checks the opened document path, records the native edit and restore, and leaves all documents open until their owned process is stopped. Fresh verifiers subsequently open groups of saved edits. Each result binds a configuration, source hash, process identity, per-process token and unique case filename. The controller checks that the original editors have exited before it starts this verification phase.

Native reference builds can run in parallel with the resident reader and independent writer processes. SDK comparisons can also run across processes. A returned comparison binds the exact input bytes and a digest of the rebuilt native observation. Preparation stage durations can overlap. Use `preparation_wall_seconds` to measure the elapsed preparation time.

## Controls and resource use

Use `--batch-size` for trials per wave and `--workers` for the maximum number of working SOLIDWORKS instances. The runner admits up to 64 trials per wave and up to 12 native workers. `--files-per-builder`, `--files-per-editor` and `--files-per-reopen` select 1–32 documents per instance. `--writer-workers` and `--comparison-workers` cap independent SDK work. An omitted pool width allows the runner to size it from ready work and available capacity. Each trial still builds two native controls and generates two writer candidates.

The capacity sampler observes Windows CPU time and available physical RAM. It reserves 2 GiB and one logical core when deciding whether to start additional work, and uses the observed native working set to refine its initial memory estimate. Each retry has a separate admission decision. An observed native sharing violation can retry the identical bytes in a fresh process with a short backoff. Every successful case must still pass the original load, edit, restore and saved-reopen checks.

`DesktopUtilization.jsonl` retains utilization samples during the campaign, and `DesktopUtilization.json` reports the summary and offline pool decisions. The guide for the [desktop batch command](SolidworksDesktopReaderWriterBatch.md) explains the known single-part workload, the saved-body reader dependency and the distinction between latency and verified throughput.
