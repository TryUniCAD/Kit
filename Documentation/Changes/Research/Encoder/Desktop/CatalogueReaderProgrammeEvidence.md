# Catalogue reader evidence in programme runs

The installed CLI reader-session acceptance probe follows the continuous SOLIDWORKS programme output layout.
It checks the published programme result, the final chunk snapshot hash, and the matching live catalogue report.
It reads the resident reader report and controller ledger from the programme's `Catalogue` subdirectory.
The existing controller completion, reader lifetime, memory, neutral-document equality, and distinct-job reuse checks remain mandatory.

Run the existing `tests/CliResearch/ReaderSession/CatalogueTests.py::CheckCatalogue` case through the complete merge-queue test suite.
The probe uses the installed CLI and a separate candidate research checkout.
It does not change application verification or conversion acceptance requirements.

Source inspection at PR #468 head `698082d3c15df593a2a8e53355427c57909cc667` identified the obsolete top-level evidence paths.
The [failed candidate run](https://github.com/TryUniCAD/Kit/actions/runs/47550809577/job/145770190434) reached that obsolete report read.
Its captured child output was absent from the job log and uploaded shard report.
This repair has not rerun native applications.
Current-revision configured review and merge-queue acceptance remain required.

## Base integration

The conflict repair integrates base `e5da87f8278de6ef42816b4a0abce9c71fdc6137` after PR #491 merged.
It preserves both automation task records and regenerates planning outputs from their combined sources.
The catalogue evidence checks remain unchanged.
The [preceding review](https://github.com/TryUniCAD/Kit/pull/468#pullrequestreview-6205187750) reported no findings and withheld approval because the PR conflicted.
The repaired head still requires fresh CI, configured approval, and queue acceptance.

The merged planning input also crossed the review reader's unchanged source limit.
The [CodeQL task history correction](../../../Ci/DecodingPrCodeql.md#planning-history-preservation) retains that historical blocker in its owning source.
The canonical task keeps its unresolved verification and project-access requirements.
Reviewer process compatibility remains required on the corrected head.

## Retained reader lifetimes

Candidate `85c94f406fa927df13109c8738fe875d0368912c` reached the [reader identity assertion](https://github.com/TryUniCAD/Kit/actions/runs/47557447575/job/145791261793).
The continuous programme can run another child to establish that completed offline work has made no further native coverage progress.
Each child owns its own reader and replaces the latest `SolidworksReaderSession.json`, while each endpoint retains its immutable `Stopped.json`.
The probe now checks every chunk's stopped reader and selects exactly one active reader for all rescan receipts.
Idle final readers cannot replace the active reader's evidence.
Every lifetime must still have one initialization, clean exit, no failures or cancellation, and positive memory observation within its inherited budget.
All rescans must share the active PID and SDK revision, retain independent ordinary SDK parity, and account for every active reader request.

The same candidate's [supervisor learning scenario](https://github.com/TryUniCAD/Kit/actions/runs/47557447575/job/145791261852) observed four estimates instead of five.
The scenario and supervisor implementation were unchanged from base `e5da87f8278de6ef42816b4a0abce9c71fdc6137`.
Its three-second default lease was shorter than the thirty-second lease already used by the related window scenario for the [documented loaded-host hazard](../../../../Gotchas/Research/Supervisor/LearningFixturesNeedSampledFreshSessions.md).
Both tool-version batches now use that same thirty-second fixture lease.
The exact five-sample, version separation, and estimate assertions remain unchanged; a failed sample count includes the supervisor events and retained session receipts.
The uploaded shard report did not retain those original receipts, so lease expiry is a source-supported failure mechanism rather than a measured classification of the missing event.
No production lease, sampler, learning threshold, or queue gate changes.

Source parsing, planning freshness, current-head CI and configured review are separate from the required fresh queue execution of both process scenarios.
No native application was run locally for this repair.
