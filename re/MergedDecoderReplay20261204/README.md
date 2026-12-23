# Merged decoder replay

Task `Replay20261204` completed the bounded offline replay and comparison on SDK `8c1b6e8c5aee5a0190730d8507cdb34f1739e17b`. Owner: jdharcourt. Agent: T3 Code Codex session `100c3313-e3dd-4430-aa6b-c231dfa6a502`, gpt-6.1-sol high. Runner: OpenAI.

## Result

All **79 selected files decoded strictly**, with zero rejected/error/partial outcomes, in **102.808 seconds** using four workers and eight batches. These are the same 57 SOLIDWORKS and 22 Fusion inputs from the previous replay, not 79 new inputs.

Independent audits verified all source path/blob/hash/size/prefix pins, SDK/tool provenance, fingerprints, neutral hashes, typed reconstruction and recomputed reader evidence. All **79 document JSON files are byte-identical to the original SDK baseline**, and every unresolved inventory is unchanged. All ten benchmark documents match their larger-run counterparts.

The merged SOLIDWORKS repair does not change the decoded output for this selected corpus. No Fusion adapter/reader changes were present in the compared source range. These observations do not establish the behavior of other inputs or invalidate the separately measured scope of that repair.

| Inventory | Count |
| --- | ---: |
| Timeline entries | 3,084 |
| Sketches | 765 |
| Parameters | 2,498 |
| Bodies | 75 |
| Unresolved observations | 21,266 |
| Newly implemented rules | 0 |
| Observed semantic output changes | 0 |

## Evidence and reproduction

[Selection.json](Selection.json) retains all original corpus pins and split labels. Holdouts remain verification-only. [ProcessResults.json](ProcessResults.json) records actual CLI commands, format batches, outcomes and times. Use fresh output directories and keep `--offline` before the tool name.

[SolidworksAudit.json](SolidworksAudit.json) and [FusionAudit.json](FusionAudit.json) contain independent source-bound verification and baseline comparisons. [Archive.json](Archive.json) identifies every member of [DecodedDocuments.tar.zst](DecodedDocuments.tar.zst): 79 unchanged documents, 79 fresh receipts and eight summaries, with 166 JSON members total. No native input or proprietary vendor software is packaged.

Verify the new package using the already merged exact-source-coverage verifier:

```sh
python3.14 re/OfflinePartCorpusReplay/Verify.py --package re/MergedDecoderReplay20261204
```

[PackageVerification.json](PackageVerification.json) verifies all 166 members, document/receipt bindings and exact coverage of all 79 unique selected sources. The compressed archive is 42,638,776 bytes; its JSON members total 574,909,645 bytes.

## Timing

The [ten-file check](Benchmark/Report.md) decoded five parts per format in 21.911 seconds overall: SOLIDWORKS 11.669 seconds and Fusion 21.885 seconds concurrently. Installation, planning and later audits are excluded; source integrity, SDK reading/validation, reconstruction, receipts and durable publication are included.

A separate instrumented replay took 2.540 seconds for SOLIDWORKS and 6.668 seconds for Fusion. It itemises source hashing, SDK preparation, decoding, reconstruction and receipt generation. Its cache/load conditions differ, and nested event totals overlap. Do not subtract it from the CLI run to attribute a launcher cost or infer a controlled performance regression.

## Boundaries and progress

Every document retains `kit.research_read_status: unqualified`. The existing [semantic backlog](../../Documentation/Reference/Research/OfflinePartSemanticBacklog.md) remains applicable to these identical outputs. Full semantic qualification, writing, editable conversion and native CAD acceptance remain open. No CAD application, API or SSH call ran, and no decoder rule was inferred or implemented.

The task's bounded decode/verify/compare exit is separate from PR CI and configured review. Existing broad feature owners remain unchanged. [Task.json](Task.json) and [ProjectClaim.json](ProjectClaim.json) retain ownership and the initial verified In Progress claim; final project progress is recorded separately. Dependencies: completed `OfflinePartCorpusReplay`; branch `feat/offline-merged-decoder-replay-20261204`; delivery [PR #465](https://github.com/TryUniCAD/Kit/pull/465) contains the decoded data; current-head CI and configured review remain separate delivery gates.

[PriorScopeLinks.json](PriorScopeLinks.json) preserves earlier replay annotations in full while concise catalogue links continue pointing to their owning evidence. [PriorDeliverySnapshot.json](PriorDeliverySnapshot.json) preserves the previous PR snapshot before its verified merged state was recorded.

## Delivery conflict repair

The task branch integrated main `d3430fa4d61ada0138ab85e0177536bb576bec3a` after the resident-reader PR merged. [PlanningConflictHistory.json](PlanningConflictHistory.json) retains both complete observations for every differing snapshot record. The current view preserves the union of records and both tasks. Generated views use the unchanged trusted planning builder.

[ConflictResolution.json](ConflictResolution.json) binds the integration parents and unchanged decoded archive. Decode evidence remains pinned to SDK `8c1b6e8c5aee5a0190730d8507cdb34f1739e17b`; the newer resident-reader workflow was not executed by this replay. The repair publication requires fresh current-head CI and configured review.

The second repair integrates main `2fa6359ee45503036edca9e45bc1b53b56ed593f` after PR #463. [PlanningConflictHistory02.json](PlanningConflictHistory02.json) retains the five newly changed source-observation pairs without rewriting the earlier history; [ConflictResolution02.json](ConflictResolution02.json) binds the unchanged archive and new integration parents. The saved native experiments merged upstream do not qualify this offline replay.
