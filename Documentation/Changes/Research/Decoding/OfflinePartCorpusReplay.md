# Offline part corpus replay

## Scope

Task `OfflinePartCorpusReplay` records an existing-file decoding campaign.
The user requested offline decoding after the initial native-access investigation.
No CAD application, API, SSH connection, writer or conversion runs in this scope.

The selected corpus contains 57 pinned SOLIDWORKS parts and 22 pinned Fusion controls.
The Fusion selection follows recorded strict successes, not partial-reader outcomes.
These are input-file counts, not counts of newly supported feature families.
Existing implementation owners retain their feature claims.

## Ownership and dependencies

The verified GitHub owner is `jdharcourt`.
The agent is T3 Code Codex session `100c3313-e3dd-4430-aa6b-c231dfa6a502`, using `gpt-6.1-sol` with high reasoning.
The runner is OpenAI.
The branch is `feat/cad-decoding-campaign-20261203`.
The SDK revision is `092fd3152f41aeaf806a19f6470edc0dbfcee6b2`.
The corpus revision is `74a0bc353421c25f7a6c539897baadf593a05766`.
Dependencies are the existing deterministic CLI, pinned Git objects and Python 3.14.
Delivery is [PR #460](https://github.com/TryUniCAD/Kit/pull/460), accepted at `25972b2c9ab65b51aff3784bdfec09b5d621bcca`. The planning closeout publication receives fresh current-head CI and configured review.

## Status and exit

The bounded replay delivery is complete at its accepted revision. All 79 selected inputs produced strict decoded documents and verified receipts.
Its bounded exit requires a recorded outcome for every selected input and verified receipts for every published document.
It also requires decoded data in the delivery PR, current-head CI and configured review.
Strict refusals remain failures for their inputs.
No partial reader fallback is permitted.

The original credential lacked project access. The user supplied a private project-enabled credential.
Live readback verifies the replay and semantic-inventory children Done.
Bounded delivery is also Done; broader feature scopes remain In Progress.
Native assignees and existing implementation ownership were preserved.
This task claims only replay evidence and does not transfer feature implementation ownership.

## Ten-file benchmark

Five SOLIDWORKS files and five Fusion files produced decoded JSON and receipts.
The concurrent CLI batches completed in 9.823 seconds.
The SOLIDWORKS batch took 5.635 seconds; the Fusion batch took 9.781 seconds.
Both batches used strict readers without CAD access.

Independent checks verified all ten input pins, receipt fingerprints, neutral hashes and typed reconstruction results.
A separate instrumented replay reproduced every decoded document byte for byte.
The outputs contain 149 timeline entries, 13 sketches, 38 parameters and ten bodies.
They retain 489 unresolved findings.
These observations establish offline decoding, not complete semantics or native acceptance.

The [research package](../../../../re/OfflinePartCorpusReplay/README.md) retains the detailed results and decoded data.

## Larger replay

All 79 inputs decoded in 51.554 seconds using four workers and eight batches.
No strict refusal, reader error or partial fallback occurred.
The documents contain 3,084 timeline entries, 765 sketches, 2,498 parameters and 75 bodies.
They retain 21,266 unresolved observations, including 2,449 native-only SOLIDWORKS definitions.
These counts do not establish complete semantic recovery.

The research package contains every decoded document and its original receipt in a Zstandard-compressed tar archive.
Its index binds all 166 JSON members by byte count and SHA-256.
Independent audits verified all source pins, fingerprints, typed reconstruction and recomputed evidence.
Process checks also refused a wrong archive digest in normal and optimized Python.
The package verifier checked every member and all document/receipt bindings in 5.183 seconds.

## Usage

Use `kit research --offline --root CHECKOUT solidworks --batch --asset PATH --output OUTPUT` for SOLIDWORKS batches.
Repeat `--asset` for each selected pinned input.
Use `kit research --offline --root CHECKOUT fusion --asset PATH --output OUTPUT` for Fusion batches.
Use Python 3.14 to run `python3.14 re/OfflinePartCorpusReplay/Verify.py` without archive extraction or CAD.
The verifier checks member integrity, receipt fingerprints, strict options, source identities and retained research markers.
It does not repeat native acceptance.
Keep each document with its receipt.
Use a new output directory for each run.

## Limits

The campaign adds no decoder rule, production support or conversion qualification.
Unresolved fields and native evidence remain explicit.
Full feature completion, writing, editability and vendor acceptance are outside this offline replay claim.

## Missing semantics and project guidance

The [semantic backlog](../../../Reference/Research/OfflinePartSemanticBacklog.md) records actionable gaps without claiming new format rules.
It separates 225 native-only user-operation occurrences from system, sketch, datum and presentation records.
Its ledgers bind every unresolved pointer and identify existing API sidecars that support offline investigation.
The [project progress change](../../Planning/ProjectProgressAccess.md) requires verified live updates and private classic-token recovery when access fails.

## CI integration repairs

The qualification-marker gotcha moved into a focused subdirectory to retain the 32-file directory limit.
Concise planning entries link [complete task records](../../../../re/OfflinePartCorpusReplay/Tasks.json), preserving ownership, branch, project IDs and exact revision evidence.
Complete duplicate integration observations moved into a linked history artifact.
The [planning input limit](../../../Gotchas/Research/Planning/PlanningReviewInputLimit.md) explains the 160,000-byte review boundary.
No review limit, CI assertion or acceptance gate changed.

The replay and gap inventory bind the original SDK baseline. PR #459 later merged at `3148537f5ee87f0a9e867386b6090f41a911e7a9`; its changed adapters were not rerun by this campaign.

## Exact source coverage repair

The package verifier now rejects duplicate selection entries and repeated receipt source paths.
It requires the receipt source set to equal the selected source set.
The original archive passes with 79 unique sources; its bytes are unchanged.
[Process evidence](../../../../re/OfflinePartCorpusReplay/SourceCoverageChecks.json) records a consistently rehashed package containing 79 named copies of one valid pair passing the previous verifier and failing the repair in normal and optimized Python.
Duplicate selection entries also fail in both modes.
The [source coverage gotcha](../../../Gotchas/Research/Readers/Qualification/PackageCountsDoNotProveSourceCoverage.md) records why document counts and member hashes alone are insufficient.

## Bounded delivery closeout

[DeliveryAcceptance.json](../../../../re/OfflinePartCorpusReplay/DeliveryAcceptance.json) records all applicable PR checks passing and verified configured approval on `25972b2c9ab65b51aff3784bdfec09b5d621bcca`.
The bounded delivery and its replay/inventory children are complete; full feature semantics and native acceptance remain open.
Complete runtime/session records remain in [Tasks.json](../../../../re/OfflinePartCorpusReplay/Tasks.json) and the live project; concise planning links retain provider, ownership and exact acceptance evidence.
The closeout publication requires its own current-head CI and configured review before handoff.
