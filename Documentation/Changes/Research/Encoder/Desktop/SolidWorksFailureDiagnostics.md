# SOLIDWORKS failed-phase diagnostics

Configured research capture preserves the original authoring exception when timing publication or preference restoration also fails.
The timing recorder caches the process identifier before native work.
Failure publication does not call the unavailable native interface to read that identifier.

The existing `first-timings.json` and `second-timings.json` reports add `failed_stage` and `failure`.
Successful phases use null values for these fields.
Failed phases retain `completed: false`, the last stage, and the original exception text with its stack.
Secondary publication and restoration failures remain visible on standard error and in the original exception's `Data` collection.
Preference restoration still runs, and its failure still rejects otherwise successful work.

No command or configuration change is required.
The reports identify a stage and captured stack, rather than proving a particular native API caused a process failure.
These are research diagnostics. They do not establish native conversion acceptance or change `portable_complete: false`.

## Verification

The existing research suite includes `FailureDiagnosticsTests.py`.
Its child PowerShell process compiles the complete capture source against the registered native interop assembly.
It then exercises the compiled receipt and cleanup boundary with no native application interface or application startup.
The check confirms failure receipt publication, cached process identity, secondary failure retention, and rejection of publication failure after successful work.
The local check passed on 2026-12-04 in 2.23 seconds.
Native reproduction with this diagnostic revision remains pending.

## Preserved observation

CD5's two failures affected different configured cases.
Attempt `18ee29f3e9d5ee8c-8bdb900a` failed offset-start sample `0984c28632171204`, capture directory `Case028a0d01a95ee890`.
Attempt `18ee2a715a3708c8-b4386aff` failed P03 sample `18cf9111594d88c8`, capture directory `Casee1e57a8cb5d61cc5`.
Each case completed both measured phases in the other attempt.
Both worker logs ended with RPC error `0x800706BA` after healthy before-controls.
Neither failed case published first-phase timings.
These receipts support an instrumentation repair, without proving a deterministic recipe defect.

## Bounded completion record

The owning automation register records the satisfied bounded exit and exact approved implementation revision.
The completion audit preserves broader semantic, native conversion and queue acceptance requirements.
Final documentation-head CI and configured review precede project closure.

The [build-failure follow-up](SolidWorksBuildFailurePreservation.md) preserves exceptions before document cleanup and records cleanup failures separately.
