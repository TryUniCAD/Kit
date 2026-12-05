# Concurrent catalogue open-attempt telemetry

Native catalogue workers now serialize each complete `open-attempts.jsonl` append through a mutex specific to its normalized output path.
The mutex wait is bounded to 45 seconds. UTF-8 output has no byte-order mark. Existing records remain in place.

Each writer preserves its record order. Across processes, record order follows mutex acquisition.
An incomplete trailing record is refused without modification. External file locks, mutex timeouts and write failures remain explicit capture failures.
When an open operation and its telemetry both fail, the worker preserves both exceptions instead of replacing the operation failure.
No option is required, and native load or qualification guards are unchanged.

The continuous programme exposed the defect when parallel workers attempted `File.AppendAllText` on the same log.
The affected capture retained its failure and later reused ten sealed cases while measuring the remaining two.
This repair addresses that demonstrated telemetry collision. It does not claim to prevent native application crashes.

The whole-source compiled Windows process proof passed in 22.39 seconds without launching CAD.
Eight writers preserved 640 Unicode JSON records, the original sentinel, every writer sequence and UTF-8 framing.
Separate real-process checks surfaced an external lock error, retained both simultaneous exceptions and refused an unchanged partial record.
All owned peer exits were confirmed. [Exact compiler and proof source hashes](../../../../../../re/automation/Acceptance/CatalogueOpenLog20261205/ProcessProof.json) are retained.
The new integration module runs through the existing shared Windows test selection.
Whole-source compilation requires the registered interop assembly and uses the existing `LoadInterop` capability check.
A host without that assembly reports the compiler boundary unavailable; it does not establish native acceptance.
Native reproduction and complete CAD conversion acceptance remain separate.

The mutex ownership and abandoned-owner handling follow the [Microsoft mutex contract](https://learn.microsoft.com/en-us/dotnet/standard/threading/mutexes).
The path key covers workers in one Windows session using the same normalized path. External aliases and nonparticipating writers remain outside that contract.

A successful open can lose its pending return when the final telemetry append throws. The emitter now cleans up the identity-checked successful document before propagating that error, preserves cleanup and logging failures together, and avoids repeating failed-open cleanup. The [ownership gotcha](../../../../../Gotchas/Research/Workers/SolidWorks/Scheduling/TelemetryFailureCancelsDocumentReturn.md) records the exact failure path. The current source-PR process proof and configured review must pass again before readiness.

## Stack maintenance

The parent integration preserves full owned cleanup, existing failure aggregation and original telemetry evidence. The log path normalizes its base directory before combining the constant filename. The process probe removes its sentinel outside assertions and drops an unused import. Windows process and native acceptance remain required on the updated revision.
