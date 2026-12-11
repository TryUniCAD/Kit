# Startup retry classification and serial recovery

Task A08-KnownSignatureRecovery. Owner: implementation worker, coordinated by the programme owner.
Project item `PVTI_lADOFJcHKs4BtfoKzhQZjP8` is verified In Progress.
Dependencies: host ladder and measured recovery work in PRs #573 and #577.
Delivery: this separate main-target PR. Exit: local process evidence and current-head configured review; native deployment acceptance remains separate.

## Purpose and prerequisites

Use the operational `ParallelHost` with the existing hash-bound host policy.
The main-target change explicitly carries `ParallelHost.py`, `MemoryAdmission.py`, and the two existing ladder process probes.
These prerequisites preserve the seven/five/three/one ladder, memory reserve, and measured-recovery receipt compatibility.
They do not deploy any runtime module.

`observe(entries)` reads complete schedule and lifetime evidence, including retries in completed schedules.
It records a known retry only when the exact WER report and linked event identify the failed process lifetime.
Missing, unreadable, mismatched, repeated, or unsuccessful evidence retains the existing fallback.
An exempt retry clears the clean-batch streak conservatively.

The guard owns observations. Operators must retain its `ParallelHostFallbackJournal`, `ParallelHostProgressJournal`, and `ParallelHostWer` directories.
Each pointer replacement archives exact predecessor bytes and new bytes under SHA-256 filenames.
Timestamped legacy fallback archives and nested historical entries remain intact.
Progress is separate from historical fallback entries and survives a restart.
Duplicate observations cannot count a batch twice.

## Historical reclassification

Prepare a JSON receipt with `kind: historical_host_reclassification`, `owner`, `reason`, and `previous_sha256`.
The predecessor digest binds the unchanged fallback pointer.
Each `drops` item contains pinned `lifetime`, `schedule`, `report`, and `event` records.
Each pinned record has an absolute `path` and a `sha256`.
The lifetime and schedule copies must have the hashes already present in the original fallback entry.
Keep the complete sibling lifetime roster beside the copied schedule.
The report must be below its retained `AppCrash_SLDWORKS.exe_*` directory.
The event is the retained XML from the application log, not an exit-code assertion.

Call `ParallelHost.reclassify(record)` under the reviewed installation boundary.
The method verifies the evidence again, appends a transition, and retains the original history.
Only validated historical drops are exempted when recomputing the effective cap.
An unclassified drop still lowers the cap and retains a serial incident if applicable.
The result cannot exceed three workers.
The method refuses another historical reclassification after a recovery or reclassification transition.

The local copied-state audit reclassifies the Run13 drop only.
Run11 remains counted because its lifetime records `unexpected_native_exit: false`.
The resulting effective cap is three. The original serial entry remains in nested history and its byte archive.
The deployment bundle retains private evidence paths outside Git.

## New serial incidents

Prepare a separate `host_incident_repair` receipt with `previous_sha256`, `owner`, `reason`, and nonempty pinned `evidence`.
Call `ParallelHost.repair(record)` after reviewing that repair.
This records clearance without removing the incident history and starts a fresh clean streak.
No receipt is created automatically merely because a retry succeeded.

Twelve consecutive new completed batches at the serial rung, with no rejected cases or failed lifetimes, permit one rise to three.
Every lifetime must show attachment and confirmed exit; checkpoint-only batches do not qualify.
The receipt binds each schedule and lifetime hash and revalidates them before the rise.
Any new qualifying exit drops the cap again, including after a rise.
Incidents, missing repair receipts, failed batches, and mismatched evidence block recovery.
Selection still requires the existing memory budget and reserve.
Higher-rung measured recovery remains owned by the separate native recovery gate.

## Verification and limits

Run `CheckKnownRecovery.py UNUSED_DIRECTORY` with the pinned Python runtime.
The shared complete suite discovers `KnownRetryTests.CheckKnownRetry`; it starts the actual filesystem process probe.
The eighteen scenarios cover signature, failed retry, repeated crash, missing report, wrong creation time, exact version, restart,
duplicate observation, threshold, upper cap, renewed fallback, incident blockage, repair requirement, broken streak, legacy load, and historical reclassification.
Optional arguments name a read-only fallback copy, a deployment-policy copy, and a reclassification proposal.
This extra process check confirms that the current live history would yield an effective three-worker cap without changing its source copy.

Twelve batches are an operational probation, not a claim that the crash is repaired.
Five of twelve recorded exits qualified for exemption; seven of 986 starts remain non-exempt.
The probability of no event in twelve independent starts at that observed non-exempt rate is approximately 91.8%.
This window provides weak statistical confidence and relies on immediate renewed fallback.
Native canary acceptance remains mandatory for claims about repaired CAD behavior.
