# Catalogue resident-reader acceptance

The installed CLI ran the complete bundled SOLIDWORKS discovery catalogue at source revision `681691cbeb88232819caaa7998301c188a0bfce1`, including the resident-reader dependency from PR #461 on merged PR #459.
The private run preset selected this checkout, baseline discovery cases and an external licensed host config with `verification_mode: fresh_process`.
The user's saved preset was not changed.

## Measured result

- Eight distinct native authoring cases served ten feature entries.
- Independent owned native processes 10204 and 10688 both exited cleanly.
- All eight native cases passed the complete verifier across 70 saved CAD files, including edits, variants, controls and fresh process reopening.
- Eight accepted controller decode jobs used resident reader PID 7548, initialization count one and clean exit zero; all 70 recorded reads matched independent ordinary SDK execution.
- Six intentionally corrupted copies of the original evidence were rejected by the complete verifier. These negative copies are not acceptance evidence.
- Ten installed reader process checks passed; the separate controller probe completed eight rescans with ordinary SDK parity using one reader.

The full command returned exit 2, `coverage_incomplete`, with no supervisor failures: 575 catalogue entries lack executable authoring recipes and ten feature entries retain unresolved decoding semantics.
All 70 native reads retained unresolved evidence.
This is a discovery baseline, not held-out qualification or production writer acceptance.
Later cancellation and startup-budget repairs retain their own process regressions; this native campaign is bound to the revision above.
At `9fe5a9f61dfa5d8bb2ec20c702316d8aa9799b9c`, all 13 pinned reader process checks passed, including eight actual controller rescans with ordinary SDK parity, active pause and abandoned-claim handling, fresh resume, startup budget enforcement and explicit reserve handling.
The repeat native authoring smoke at that revision was blocked by the shared oracle's other owner after three attempts; it accepted no native samples.
At `519bae0d1f2c53a460b52136d1a48c310d5d45d1`, a separate controller replay submitted eight new decode jobs using the genuine previously accepted native capture bundles.
The probe preserved all nine original ledger rows, completed all eight new jobs through reader PID 12016 with one initialization and clean exit, and matched every one of the 70 archive results against both the prior record and an independent ordinary SDK execution.
The replay registry contained only the decoder, so it launched no native application and claims no new native capture.

## Retained files

`WorkflowEvidence.tar.xz` contains the original `FreshFull` run, native CAD files, native and controller receipts, owned-process exits, controls, accepted bundles and content-addressed controller store.
Its `BossBudget` records contain separate rescan parity evidence; their attempted native control verification was `invalid_batch` because the full authoring run owned the oracle.
The successful native evidence is the `FreshFull` campaign.
`WorkflowManifest.json` records every member's size and hash, the archive hash and inspection outcome.
Every archive member was checked: only text records, controller SQLite state, verified CAD files and CAD-only ZIP bundles are retained; vendor software is excluded.

`NativeAcceptance.json` contains the native roster, exact hashes, independent decoder parity, unresolved reasons and six negative-check outcomes.
`RescanAcceptance.json` records the independent controller probe.
`TaskRecordHistory.json` preserves the full task records moved out of the bounded planning input.
`FinalProcessVerification.json` and `FinalRescanAcceptance.json` retain the final process suite and controller results.
`BlockedNativeRepeat.tar.xz` and its manifest retain the refused native repeat separately from accepted evidence.
`ReplayAcceptance.json` and `ReplayLedgerExcerpt.json` retain the latest controller job receipts, prior capture pins and exact archive/neutral hashes.
`EarlierRejectedEvidence.tar.xz` and its separate manifest retain the original rejected face-supported-circle case and occupied-oracle control reports from revision `d1f65e8d9c94905d2bb23a1905c0afa5d41c0916`; they are not substituted for successful evidence.

## Reproduce verification

Extract the archive into an unused task-owned directory, then run with Python 3.14 and the checkout's pinned dependencies:

```powershell
python re/automation/Acceptance/CatalogueResident20261203/Verify.py CHECKOUT EXTRACTED/FreshFull UNUSED_REPORT.json
```

The verifier checks all original native receipts and files, controller-accepted bundle bindings and independent SDK output parity.
It also creates uniquely named negative evidence copies beside the extracted run and proves they are rejected.
It does not launch a native application.
Use the stated source revision when reproducing the campaign's exact decoded output.

Verify the later resident controller path from those genuine accepted native inputs:

```powershell
python re/automation/Acceptance/CatalogueResident20261203/Replay.py CHECKOUT EXTRACTED/FreshFull UNUSED_REPLAY_DIRECTORY
```

This uses a private copy of the original controller store, submits new jobs at the selected checkout revision, and compares current resident results to ordinary SDK reads.
The source-bound prior-record comparison is intended for the recorded SDK revision; deliberate future semantic changes require separate evidence.

Repeat actual native authoring through the installed command with a trusted checkout and licensed external host config:

```powershell
kit run --root CHECKOUT solidworks --catalogue CHECKOUT/re/solidworks/PlannerCatalog/Sources/FeaturePlan.json --author-samples --capture-mode discovery --authoring-grid baseline --solidworks-host EXTERNAL_FRESH_PROCESS_HOST.json --native-ready --directory UNUSED_OUTPUT
```

Task `SolidWorksCatalogueResident`, owner Stephen316 / Codex `/root`, is delivered by [PR #462](https://github.com/TryUniCAD/Kit/pull/462).
Configured review, current-head CI and merge-group acceptance are separate gates.
