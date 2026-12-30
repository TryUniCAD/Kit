# Paired supplemental evidence preflight

## Purpose and scope

`re/automation/PairedEvidenceManifest.py` validates a sealed supplemental-evidence request before coordinated admission.
It preserves the original captures, receipts, measurements and family splits.
It does not replace `PairedCaptureIntake.py`.
The optional Fusion replay uses the recovered original intake implementation.
It never qualifies a pair or changes a reader's frozen rules.

The command runs the public SOLIDWORKS principal, circle and cut verifiers on the operator's original receipt chains.
A copied normalized report cannot substitute for those inputs.
The replay must reproduce the independently supplied normalized-report digest.
Its exact native roster must also match both the selected historical capture and target Git revisions.

The SOLIDWORKS adapters cover P01/P03 principal observations, P02 circle observations and P04 cut body measurements.
Fusion P01–P04 can replay an independently sealed original Phase A/B run.
Fusion and SOLIDWORKS P04 also accept legacy records that identify only a source handoff.
Every report still returns blocked readiness without evaluating paired qualification.
P05 and its descendants remain outside this command.

## Before you start

Use Python 3.11 or later and Git in a complete checkout with the required source and capture commits.
Use the repository's pinned research environment when a public verifier needs the SDK.
The checkout's `HEAD` must equal the manifest's target revision.
Tracked source under `src/` and `re/automation/` must match that checkout.
For a SOLIDWORKS P04 replay, keep the tracked files under `re/Fusion/Study/` unchanged.

Obtain the manifest SHA-256 from its independent owner before reading the file.
Obtain the input and normalized-report digests from the retained native run's independent record.
Keep private evidence outside the checkout in a dedicated directory.
Use absolute paths without symlinks or Windows reparse points, including their parent directories.

## Manifest contract

The JSON object has exactly these fields.
Duplicate keys and unknown fields are refused.

| Field                   | Required value                                                                 |
| ----------------------- | ------------------------------------------------------------------------------ |
| `version`               | Integer `1`                                                                    |
| `scope`                 | `paired_supplemental_preflight`                                                |
| `target_revision`       | Full lowercase Git commit SHA for the current checkout                         |
| `capture_revision`      | Full lowercase Git commit SHA retaining the original selected captures         |
| `frozen_rules_revision` | Full lowercase Git commit SHA reserved for subsequent frozen-rule adjudication |
| `specifications_sha256` | SHA-256 of `re/automation/PairSpecs.json` at the target revision               |
| `recipes`               | Sorted, unique selection from P01, P02, P03 and P04                            |
| `evidence`              | Exactly one SOLIDWORKS and one Fusion record for every selected recipe         |

Every evidence record contains `application`, `recipe` and the full native collector `source_revision`.
For a legacy Fusion or SOLIDWORKS P04 handoff, add only `handoff_revision`, the full handoff commit SHA.
The handoff result identifies whether both source commits are locally available.
Available source commits alone cannot verify a readback.

For a SOLIDWORKS P01–P04 replay, add the following fields and omit `handoff_revision`.
An optional Fusion replay record uses these same fields plus `handoff_revision`.

| Field               | Required value                                                                                           |
| ------------------- | -------------------------------------------------------------------------------------------------------- |
| `verifier_revision` | Full commit SHA containing the public verifier source                                                    |
| `verifier_sha256`   | SHA-256 of that verifier's committed bytes, which must match the local source                            |
| `input_directory`   | Relative directory beneath the private evidence root, with no absolute path or parent traversal          |
| `input_sha256`      | P01/P03 dispatch digest, P02/P04 readback receipt digest or Fusion Phase B measurements digest (SHA-256) |
| `report_sha256`     | SHA-256 of the exact normalized JSON emitted by the public verifier, including its terminal newline      |

For Fusion, `input_sha256` is the independently recorded Phase B measurements digest.
Its private directory contains the original plan, both phase receipts, both measurements, and every fresh archive named by that plan.
`source_revision` identifies the original collector; `handoff_revision` identifies its retained authoring graph.
`verifier_revision` identifies the integrated verifier source used for this replay.
The command checks all three Fusion verifier files against that exact revision.
It never executes a manifest-selected program.

The recovered verifier checks the original source pins, historical archive roster, healthy controls, restart identity, and constraint/dimension targets.
Both historical and current native archive rosters must match the selected recipe.
The normalized replay digest covers the complete original run, including recipes outside the selected lane.
P02 retains its qualification reservation; replay does not fit or evaluate frozen reader rules.
P05 is refused.
The [recovery change](Admission/RecoveredFusionEvidence.md) records the evidence and remaining limits.

For a [separate Windows operator run](Admission/PairedSourceReplay.md#prepare-a-separate-windows-run), add `lineage_revision` to the Fusion replay record.
Set it to the full historical revision in `CaptureLineage.json`.
Use the exact new operator commit for both `source_revision` and `handoff_revision`. It must be an ancestor of the target or the target itself.
Pin `WindowsPairEvidence.py` at the verifier revision. Use the independent Phase B measurements hash and the complete Windows verification report hash.
Use one dedicated directory for the plan, receipts, measurements and fresh archives from that run.
This option does not change the original handoff verifier or authorize a worker to launch a native application.

P01/P03 use `PrincipalReadbackEvidence.report` and its documented dispatch, plan, measurements and receipt layout.
P02 uses `CircleReadbackEvidence.verify` and its documented plan, measurements and receipt layout.
Each source pin, native owner, control and original archive check remains in that existing verifier.
The preflight does not execute a manifest-selected program or import a supplied module.

### SOLIDWORKS P04 replay

Set `application` to `solidworks` and `recipe` to `P04`.
Use the collector commit from the private `plan.json` for `source_revision`.
Pin the committed bytes of [P04FinalBodyEvidence.py](../../../../re/automation/P04FinalBodyEvidence.py) with `verifier_revision` and `verifier_sha256`.
Set `input_directory` to the relative directory containing the original `receipt.json`, `plan.json` and `measurements.json`.
Use the private receipt digest for `input_sha256`.
Use the normalized final body comparison digest for `report_sha256`.
The [historical comparison](../Readers/Comparison/HistoricalCutBodyEvidence.md) lists the digests for the run at `face264e`.

The verifier checks the collector source, both controls, application exit, supporting faces and the eleven distinct variants.
The preflight checks the paired specification and both P04 capture directories against `89c25945f5833ad9c3a1c6c683df510b5702dd54`.
It verifies both sets of eleven archives at `capture_revision` and `target_revision`.
The historical Fusion measurements do not replace the required Fusion evidence record.
See [sealed cut readback](Admission/SealedCutReadback.md) for the observation phases and verification limits.

## Procedure

1. Create and independently seal the manifest with the owning native operator.
2. Place each original receipt chain in its declared private directory.
3. Run the preflight with the independently supplied manifest digest.

```shell
python re/automation/PairedEvidenceManifest.py \
  --manifest /private/path/PairedEvidence.json \
  --manifest-sha256 MANIFEST_SHA256 \
  --evidence-root /private/path/NativeEvidence
```

Replace the example paths and digest before running the command.
The command reads evidence and writes its JSON report to standard output.
It does not write artifacts or change controller state.

## Expected result and failures

Every report retains `qualified_pairs: 0` and `qualification: not_evaluated`.
The requested frozen-rule revision is recorded without executing it or consuming holdout files.
A successfully replayed public lane reports `verified_same_format_observations`.
A missing private directory reports `waiting_private_evidence`.
Legacy handoff-only records report `waiting_source_handoff` even when both source commits are available.
An admitted Fusion raw-chain replay reports `verified_same_format_observations` and retains per-recipe binding counts.
This observation does not remove the original capture blockers or qualify a native pair.

| Exit | Meaning                                                                         | Required action                                                                       |
| ---- | ------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| `1`  | Invalid manifest, changed pin, unsafe custody path, or refused raw-chain replay | Restore the independently pinned inputs or resolve the stated contract error          |
| `2`  | Dependency report produced, with readiness blocked                              | Supply the missing private evidence or source-only handoff through its existing owner |

There is no qualification-success exit.
The separate admission owner must adjudicate complementary evidence and frozen-reader outcomes.
Source existence, a digest match and a single-vendor replay do not establish paired qualification or native conversion support.

The manifest limit is 1 MiB.
Private receipt files are limited to 32 MiB each, with at most 64 entries and one nested directory level.
Pinned source and native archive reads retain the command's bounded Git-output limit.
Symlinks, reparse points, path escapes, duplicate application/recipe identities and oversized inputs are refused.

## Verification evidence

The [P04 verification record](Admission/SealedCutReadback.md#verification) separates the current preflight checks from the historical measurements.

### Original preflight and operator replay

Source inspection at `adee447ebc3e8202f167d54d31af5adba4fe60d7` confirmed the two public verifier APIs and their normalized serialization.
The source-only Fusion handoff commits `9cc97c48621fe46d88916100e72259618182f3d6` and `27c0d9d0b995da4ac7a7704d26b3b5716c10ca6e` were unavailable locally.
GitHub's commit API returned 404 for both in the base and head repositories during this audit.
The [handoff owner](https://github.com/TryUniCAD/Kit/pull/94#issuecomment-6921995314) retains those source commits and private evidence locally.

The original hosted archive process cases invoke the real standalone command with committed Git source pins.
They cover blocked readiness, exact source/specification pins, dual-application identity, forbidden P05 selection, manifest seals, size limits and linked paths.
Both original public verifier entry points must refuse a normalized JSON object presented as their raw receipt chain.
The initial audit ran no local tests, collection, decoder experiments or native applications.
Positive replay of the private licensed reports and exact-head hosted results remain separate evidence requirements.

The [owning operator subsequently reported a sealed public-chain replay](https://github.com/TryUniCAD/Kit/pull/94#issuecomment-6926463528) from a clean detached checkout at reserved revision `f8a4dc7686dece8d44719b12721105a63864a365`.
The original capture revision was `89c25945f5833ad9c3a1c6c683df510b5702dd54`.
The manifest SHA-256 was `58272fcf58297f1ffcb2d84d04f3a3dbb3bc9a86d34322c89fa61ec6c8393457`.
The 2,908-byte report SHA-256 was `294a4b5cec7dc92aefa258e67e9d9321defe56ee2145793f9af87f5d1362ee08`.

P01 and P03 SOLIDWORKS reported `verified_same_format_observations` for six and eight original saves through collector `0d527bb9ec59f7728545cd6aacfa98eb5951549b`.
Their principal report SHA-256 was `49f1ce0ed13f2c0092d37bff80125ee0dc5072ffff630750648a8fda792980bf`.
P02 reported the same outcome for five original saves through collector `76f2b6195d51fda108f0767807b1390fd89d99d1`, with report SHA-256 `51cc9f750cd870bd83c20d68b7894195ff9da3c00b508c9c2950b3b8e6f2df07`.

The command exited `2` with blocked readiness.
All three Fusion lanes retained `waiting_source_handoff` and unavailable source commits.
Qualification remained `not_evaluated`, with zero qualified pairs.
Original P04 admission remained separate, and P05 was untouched.
The original artifacts and sealed reports remain in their private custody; this records the operator's published observation rather than a local rerun or native-conversion acceptance.

## Related information

- [Paired capture intake](../PairedCaptureIntake.md)
- [Original lineage audit](../PairedCaptureLineageAudit.md)
- [Principal readback contract](../Workers/SolidWorks/PrincipalReadback.md)
- [P02 circle contract](../Workers/SolidWorks/CircleBindingReadback.md)
- [Step register](../../../Reference/Research/AutomationSteps.md)
