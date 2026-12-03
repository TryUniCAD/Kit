# Offline part corpus replay

Task `OfflinePartCorpusReplay` completed its bounded delivery exit at `25972b2c9ab65b51aff3784bdfec09b5d621bcca`: offline inputs, package checks, every applicable PR check and configured approval passed.
[DeliveryAcceptance.json](DeliveryAcceptance.json) retains the exact revision, check inventory and scoped approval evidence.
The planning closeout publishes that historical acceptance; its own current-head CI and review are verified separately.
Owner: jdharcourt. Agent: T3 Code Codex session `100c3313-e3dd-4430-aa6b-c231dfa6a502`, `gpt-6.1-sol`, high reasoning. Runner: OpenAI.

## Result

The complete selected batch produced **79 decoded documents and 79 receipts in 51.554 seconds**, using four workers and eight strict CLI batches.
No partial reader fallback, CAD application, CAD API, SSH connection, writer or conversion was used.
The SDK is pinned to `092fd3152f41aeaf806a19f6470edc0dbfcee6b2`; the corpus is pinned to `74a0bc353421c25f7a6c539897baadf593a05766`.

| Inventory | SOLIDWORKS | Fusion | Total |
| --- | ---: | ---: | ---: |
| Input files / decoded documents | 57 | 22 | 79 |
| Strict refusals / reader errors / partial fallbacks | 0 | 0 | 0 |
| Timeline entries | 3,044 | 40 | 3,084 |
| Sketches | 743 | 22 | 765 |
| Parameters | 2,456 | 42 | 2,498 |
| Bodies | 57 | 18 | 75 |
| Unresolved observations | 21,244 | 22 | 21,266 |

Four Fusion dimension-only sketches legitimately have no bodies.
The SOLIDWORKS timeline contains 595 typed feature definitions: 401 extrusions, 86 fillets, 56 chamfers, 30 revolutions, 17 planes and five shells.
Its other 2,449 entries retain `NativeFeatureDefinition` rather than claiming portable semantics.
Fusion contains 18 `DistanceExtrude` definitions and 22 typed sketch-reference steps.
These are inventories of decoded data, not counts of newly reverse-engineered or fully qualified feature families.
No new format rule was inferred or implemented.

The 57 SOLIDWORKS inputs are the non-quarantined part files in the pinned corpus.
The 22 Fusion inputs have matching path/blob/SHA records and prior strict-success outcomes in `re/automation/FusionOutcomes.json`.
This bounds the replay to existing supported inputs instead of treating hundreds of unsupported inputs as successful work.
Holdout inputs were replayed for verification only; none trained a new rule.
Existing feature implementation owners retain their claims.
The baseline predates PR #459, merged at `3148537f5ee87f0a9e867386b6090f41a911e7a9`; this evidence does not measure its changed adapters.

## Decoded data and verification

[DecodedDocuments.tar.zst](DecodedDocuments.tar.zst) contains the actual unchanged JSON: 79 documents, their 79 receipts and eight batch summaries.
[Archive.json](Archive.json) identifies every member by relative path, byte count and SHA-256, and binds the compressed archive.
The archive is 42,638,904 bytes; its JSON members total 574,909,645 bytes.
Its 166 members contain no native source file, executable, library, installer or decompiled vendor listing.

[Selection.json](Selection.json) preserves all source pins, source split labels and selection policy.
[ProcessResults.json](ProcessResults.json) preserves batch commands, outcomes and wall times; `${checkout}` and `${run}` replace private absolute paths.
[Result.json](Result.json) gives the bounded result and acceptance limits.
[SOLIDWORKS audit](SolidworksAudit.json) and [Fusion audit](FusionAudit.json) independently verify source path/blob/SHA/size/prefix pins, source/tool hashes, receipt fingerprints, neutral hashes, typed reconstruction and recomputed reader evidence.
The [package check](PackageVerification.json) verified every archived member and all 79 document/receipt bindings in 5.183 seconds.

Use Python 3.14 to verify the archive without extraction or CAD:

```sh
python3.14 re/OfflinePartCorpusReplay/Verify.py
```

[Refusal checks](PackageRefusals.json) rejected a deliberately wrong archive digest in normal and optimized Python processes.

The verifier checks compressed and member hashes, member types and sizes, all receipt fingerprints, source identities, strict options and retained research markers.
It rejects duplicate selection entries and repeated receipt source paths, then requires exact coverage of all 79 selected sources.
[SourceCoverageChecks.json](SourceCoverageChecks.json) records the original archive passing and a consistently rehashed duplicate-source package passing the previous verifier but failing the repaired verifier in normal and optimized Python.
Duplicate selection entries are also refused in both modes.
It does not replace the independently recorded typed reconstruction or native acceptance.

## Ten-file timing baseline

The [itemised benchmark](Benchmark/Report.md) decoded five real SOLIDWORKS files and five real Fusion extrusion controls in 9.823 seconds overall.
The format batches ran concurrently: SOLIDWORKS took 5.635 seconds and Fusion took 9.781 seconds.
The timed CLI work includes source integrity, decoding, typed JSON reconstruction and durable publication.
It excludes installation, earlier preparation and subsequent independent audits.

A separate instrumented replay itemises parsing, source hashing, JSON reconstruction and receipt output; its cache conditions differ.
Both that replay and the larger campaign produced byte-identical documents for all ten benchmark inputs.
[BenchmarkOverlap.json](BenchmarkOverlap.json) records the ten comparisons.
The full CLI workflow exceeded a three-second target; no threshold or check was weakened.

An earlier five-file Fusion sketch trial strictly rejected unsupported semantics, rather than producing partial documents.
Those failures informed the supported-control selection; they are not included among the 79 selected successful inputs.
The interrupted initial large-scope attempt remains outside this completed replay and supplied no accepted evidence.

## Acceptance limits and status

Every decoded document retains `kit.research_read_status: unqualified`.
The SOLIDWORKS findings include retained native bytes, native-only definitions and incomplete portable interpretations.
Each Fusion receipt retains the missing independent source/native inventory observation.
Complete semantic recovery, writing, lossless conversion, editability and native acceptance remain unverified.
`portable_complete` remains false.

Live project progress was synchronized after the user supplied a private project-enabled credential.
[ProjectSync.json](ProjectSync.json) verifies the replay, inventory and bounded delivery Done against [the accepted revision](DeliveryAcceptance.json); broader feature scopes stay In Progress.
Existing feature owners were preserved; the new task records have native assignees, Agent and provider Runner.
The broader feature and conversion scopes remain unfinished.
See the [change entry](../../Documentation/Changes/Research/Decoding/OfflinePartCorpusReplay.md) and [planning record](../../Documentation/Planning/Links.json).

## Missing semantics

The [actionable semantic backlog](../../Documentation/Reference/Research/OfflinePartSemanticBacklog.md) distinguishes actual gaps, bookkeeping and qualification obligations.
The [complete SOLIDWORKS ledger](Semantics/SolidworksGaps.json) retains all 21,244 receipt pointers and input hashes.
The [Fusion ledger](Semantics/FusionGaps.json) identifies saved API evidence available offline and the five separate strict sketch refusals.
The original offline replay added no new decoding rule.

[Tasks.json](Tasks.json) retains complete task records, revision evidence and project identities behind the concise generated planning entries.
