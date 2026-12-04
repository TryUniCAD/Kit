# Catalogue desktop batching

The catalogue authoring path can use the owned desktop process scheduler without changing its typed native recipes or per-case decoder dependencies.

Add these optional fields to the private SOLIDWORKS host JSON:

```json
{
  "verification_mode": "fresh_process",
  "desktop_workers": 3,
  "desktop_group_size": 4,
  "desktop_schedule": "staggered"
}
```

Keep the installed `executable` and `interop_assembly` fields. `desktop_workers` is a ceiling from 1 through 32. `desktop_group_size` is 1 through 12 recipes, further partitioned so one process never owns repeated recipe filenames. `staggered` overlaps a completed group's fresh verification with other groups' authoring. `phased` finishes all author groups before starting fresh verification groups. Without `desktop_workers`, existing catalogue execution is unchanged. These settings require `fresh_process` and cannot qualify document-reopen evidence.

The existing desktop admission monitor samples CPU, physical memory and Windows commit headroom. It reserves 2 GiB and one CPU core, staggers launches and bounds simultaneous startup. Initial estimates count every conservatively planned retained document, including the stock control and generated saves. Observed process CPU, working set and commit update subsequent admission. A requested ceiling is never a promise that that many instances will fit.

Each group uses the existing typed C# catalogue builder. Save calls share the existing desktop campaign mutex convention and record lock wait time. The author retains its saved baselines. The fresh verifier closes editable working documents before reopening their saved files, then retains completed saved-file reads. A retained read-only stock control prevents a sole writable document close during editing. Each phase measures additional before/after controls and records its retained file roster and hashes. The application is force-stopped only through its held process handle; receipts explicitly report `normal_exit_requested: false` and `owned_force_stop`. The verifier requires different process identities/nonces, confirmed exits, and author exit before verifier startup. Existing per-case geometry, edit, source, save and hash checks remain mandatory.

A native infrastructure failure preserves the attempt under `NativeAttempts` and enters the existing controller's bounded capture retry. No successful case is inferred from an interrupted group. Unknown exits block further native launches. Existing owner mutex and idle-host checks preserve other sessions.

Inspect `DesktopSchedule.json`, `DesktopUtilization.jsonl`, `DesktopUtilization.json`, each phase's `Worker.log`, `Attached.json` and `Lifetime.json`, plus the case owner/native receipts. The schedule's wall time covers group preparation through cleanup. Compare whole catalogue invocations externally to include controller preparation, retries, packaging and shutdown. Use identical selected cases and hashes across schedules. Source/template trial rates do not measure catalogue throughput.

Verification before native sampling: Python compilation and Windows PowerShell 5.1 compilation of all typed C# catalogue sources passed without launching the application. The locked Python 3.14.6 unavailable-host catalogue subprocess and resume check passed (1 case in 68.55 seconds). A real prepare-only invocation regenerated 12 cases from the original 62-case campaign and exactly matched all complete case records. Licensed matched-case timing remains pending. No catalogue speed improvement or production conversion acceptance is claimed by this implementation entry.

To measure the complete catalogue subprocess, invoke `re/automation/EncoderRoundTrip/MeasureCatalogueCommand.py --root SOURCE --directory NEW_OUTPUT --cases MATCHED_CASES_JSON --host HOST_JSON --seconds 1800` with the locked Python 3.14 development environment. The wrapper begins its host monitor before spawning the public `python -m KitCli run --root SOURCE solidworks` programme command and samples through process exit. It retains `WholeCommand.json` with source/input pins, return code, complete child wall time, programme result, nested catalogue result and chunk receipts, plus `WholeTimeline.jsonl` with CPU, physical RAM and commit percentages. `WholeResources/` keeps the original unmodified monitor samples. The wrapper sets source-owned `Cli` and `src` import paths, uses explicit case overrides with the baseline grid, and retains the actual CLI and nested catalogue return codes. Cancellation requests graceful owned-command shutdown, then confirms job descendant exits before ending resource sampling. The scheduler declares version 1 at `re/automation/InferenceGrid/Authoring/CatalogueDesktopCapability.json`; automatic host defaults can check this marker before adding desktop keys to an older checkout. Exit code 2 remains unresolved coverage, not complete conversion. Compare fresh directories and hosts against the same immutable case file; keep an external stopwatch if interpreter startup must also enter the measurement.

The first public functional sample at combined revision `5788a2d1b54de2b0f1085cfc8897115ebb04f7b1` failed before authoring because PowerShell could not bind a COM wrapper to the new typed interface parameter. Its first native capture attempt took 22.295 seconds and qualified no cases. The entrypoint now accepts an object and checks the interface inside compiled C#, matching existing catalogue entrypoints. [COM binder limitation](../../../../Gotchas/Research/Workers/SolidWorks/Interop/PowerShellComInterfaceParameters.md). Fresh native verification remains required; failed attempts remain part of the complete command wall time.

The subsequent public sample at `517d8d43f292b474f4697bd1cd6fadcc72ec0387` exposed warning 128 when reopening the retained stock control. The original native warning guard rejected all cases, with a 101.183-second failed chunk. Stock-control measurement now retrieves and remeasures only its exact retained read-only document, records that no new open call occurred, and verifies its unchanged hash. Candidate and saved-file open guards are unchanged. [Retained control warning](../../../../Gotchas/Research/Workers/SolidWorks/Interop/RetainedControlOpenWarnings.md). No throughput or qualification claim follows from either failed sample.
