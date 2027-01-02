# Reuse writer source decodes and native edge readings

The SOLIDWORKS desktop trial command with `--source-cache on` decodes the writer's
source once during campaign preparation. It saves the canonical neutral bytes in
`WriterSource.json`. Every trial verifies the source, neutral and checkout pins
before generating its reconstruction and edited candidate. Each writer keeps its
own document, prepared inputs, candidate files and replay receipts. With
`--source-cache off`, each writer decodes the original independently.

The native measurement worker reads each supported body edge and indexes its
geometry by its document-scoped persistent reference. It walks the face loops
in native order and reuses the measured endpoints for matching edges. An absent,
unmatched or ambiguous reference takes the direct measurement path. Each
snapshot builds its own index, including after an edit, rebuild or reopen.

A Windows process comparison at one fixed native locator reproduced identical
neutral bytes, both prepared writer inputs, both native candidates and the run
fingerprint. Altering the shared neutral file refused both candidates.

On SOLIDWORKS 2026 build 34.4.1, the measured seven-sided prism had 21 edges.
All 42 face-loop occurrences matched the body index. Six interleaved direct
and six indexed measurements returned identical ordered geometry. Median
measurement time for this body was 0.599 seconds direct and 0.300 seconds
indexed. These times cover the body traversal on this input.

The [24-trial campaign](../../../../../re/automation/Acceptance/DesktopWriterReuse/Measured.json)
at `4b62d9eed` exercised the changes together with trial-grouped fresh
reopens. All 24 writers reused the source. All 96 original cases, 96 fresh
reopens and 48 writer receipts passed, with healthy controls. The campaign
took 742.026 seconds. The first provisional result arrived at 549.900 seconds,
139.365 seconds before the last. Final trial results arrived from 728.144 to
740.477 seconds.

The earlier identical-depth, identical-group-size run took 555.034 seconds.
The host recorded 495 commit-admission wait samples in the new run and 305
in the earlier one. Summed editor process time fell from 493.97 to 407.17
seconds. Summed reopen process time rose from 151.74 to 187.95 seconds.
These process times overlap. The new run took longer overall.

## Native phase disk reserve

Set `KIT_DESKTOP_MIN_SYSTEM_FREE_BYTES` to explicitly require a system-drive reserve before every owned native application launch, including retries and standby admission. It is unset by default. Accepted values range from 512 MiB to 64 GiB. Guarded execution also requires resolved temporary storage on another drive and at least 4 GiB free there. Invalid configuration or an unmet reserve raises before the application starts; it does not weaken native acceptance or create a passed measurement.

For the proposed bounded smoke, use child-only TEMP/TMP on D, a 640 MiB initial C floor, a 512 MiB per-phase floor, one batch, one worker, two depth trials and no standby. A monitor can request draining when the floor is crossed; active owned work is not forcibly killed. A duration limit requests draining rather than a hard process deadline.

Verification is restricted to read-only disk/temporary-path admission checks. No native smoke, monitor or CAD process has been launched. The earlier automatic approval rejection remains in force until a fresh concrete guarded smoke receives approval. A short smoke does not authorize an overnight run or establish a historical disk peak.

Six actual filesystem command checks passed without native execution: unset, valid private D temporary storage, malformed value, below-minimum value, unavailable reserve and same-drive temporary storage. The retained `DiskGuardProof.json` records actual results. The source hook is in the common native `try_launch`, covering native retries and standby as well as ordinary phases. No monitor or smoke process was started.

## Owned native heap failure retry

Reader-writer desktop sessions now defer an otherwise incomplete worker failure until owned-process exit is confirmed. The witnessed `<unknown>.Name` AttributeError is retryable only when the attached owned process exits unforced with Windows STATUS_HEAP_CORRUPTION (0xC0000374). The original failure and cleanup details remain in their session folder; the lifetime records the confirmed crash and bounded backoff.

The existing attempt limit, fresh process ownership, source hashes and complete healthy-control native acceptance remain mandatory. A live or forcibly stopped process, unconfirmed exit, other error, or explicit load/save rejection cannot use this rule. Exhaustion remains a failed group. Capacity reports distinguish native heap failures from clean reopen failures.

The actual blocked batch 5 evidence is retained under `re/automation/Acceptance/NativeHeapFailure20261207`. Its native process exited -1073740940 after the nonretryable worker AttributeError; termination AccessDenied was secondary. Four real owned-process protocol scenarios passed: fresh retry succeeds, retries exhaust, a live-server Name failure stays blocked, and an unrelated validation failure stays blocked despite a fatal application-peer exit. The peers were Python processes with genuine Windows ownership/exit records; no CAD process was launched. Fresh native acceptance remains pending. This repairs retry handling; it does not prove a vendor heap defect has disappeared or establish a codec rejection.
