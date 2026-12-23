# ACT tail layout audit

`CadCampaignFusionActTail` is a research-only campaign child. It audits 39 immutable existing archives: the prior 25 typed attribute/feature controls, six recorded repeated-save controls, four prior long-tail controls and their four independently recorded original sources. [InputScope.json](InputScope.json) explicitly fixes every input hash and 14 source-related comparisons. No automatic corpus expansion, native execution or production change occurs.

The audit closes all 367 indexed ACT record frames and saved members. Each nonfinal record ends exactly at its next indexed header; each final typed prefix re-emits exactly. Complete ACT metadata and bulk bytes re-emit exactly with the existing separately retained tail. These are source-bound parsing/preservation observations, not proof of tail semantics or generated conversion acceptance.

## Layout result

The corpus contains 118 retained tail bytes: 25 archives have none, ten have two bytes, two have 28, one has 26 and one has 16. Raw tail bytes are not published; they may contain private memory contents. The evidence records lengths, hashes and exact-equality predicates only.

The last record's declared lineage is `RevGUIDACTDataManyMetaType` → empty `ACTChangeDataManyMetaType` → inherited `actIdentifier`. Its saved fields use the existing typed `revGuidMap` and UTF-16 identifier grammar. Recorded runtime reflection names no additional own tail member. The reflection capture itself does not claim complete wire-schema knowledge, and uninitialized base metadata remains explicit.

The offset shift in campaign edits starts in an earlier record: `ACTComponentMetaType.name` changes from `(Unsaved)` (nine UTF-16 code units) to `Untitled` (eight). Its field shrinks two bytes. Every subsequent indexed record moves back two bytes, while the bulk length stays fixed. The final typed record's field widths do not change. The long-tail controls have analogous name reductions: 22→8, 22→8, 21→8 and 16→8 code units.

## Explicit hypotheses

All formulas use actual decoded ACT component names, not document filenames or lookup values. Every paired record has the same owner/class census, and the audit separately checks unchanged widths of every non-name field, every frame and every record header. Only the component-name field accounts for the typed extent change.

| Tested hypothesis                                                                                         | Observed result                                                                                                                                                                |
| --------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `newTailBytes == 2 * (oldNameUtf16Units - newNameUtf16Units)`                                             | Matches 12/14 pairs, including all six campaign edits and all four long tails. Fails both Plane save/reopen pairs, which retain two bytes despite an unchanged eight-unit name |
| `newTailBytes == oldTailBytes + 2 * (oldNameUtf16Units - newNameUtf16Units)`, with all other width guards | Matches all 14 recorded pairs                                                                                                                                                  |
| Exact current tail bytes equal the corresponding prior bulk suffix                                        | Matches only 2/13 nonempty comparisons. Fails all six campaign edits, all four long-tail cases and Plane reopen                                                                |

The cumulative formula describes the measured retained extent. It does not establish a general allocation rule, the source of the byte values, an ignored-byte domain or permission to regenerate them. Prior-suffix replay is contradicted by the main edit corpus. A tail-byte allowlist, fixed zeros or copying prior suffix bytes would therefore be unsupported.

The actual two nonempty suffix equalities are Fresh reopen and the unchanged Plane second save. A zero-length comparison is recorded separately as trivial. Plane reopen retains identical component-name length and bulk extent but changes tail bytes. These observations prevent treating matching lengths or one matching suffix as byte semantics.

## Reproduce

Use the accepted authored source snapshot at `/private/tmp/KitFusionHoleReader501af20261204`, from `git archive 501af185c4a3a3d8ab0086caa4307baf06a88760 src`, with its existing `SourceCustody.json`. The command checks all 4,779 initial files against custody and records the actual imported-module/Fusion-data closure separately. Active changes in the campaign checkout do not alter this snapshot.

```sh
.venv/bin/python re/CadCampaign20261204/FusionActTail/Verify.py \
  --root /private/tmp/KitCadCampaign20261204-1144 \
  --reader-root /private/tmp/KitFusionHoleReader501af20261204 \
  --pins re/CadCampaign20261204/FusionActTail/Evidence/SourcePins.json \
  --output /private/tmp/KitFusionActRootReviewNew
```

Use a new external output directory. The command checks source, inputs, captured reflection and lineage facts before and after the audit. Every archive is audited twice for identical results. A mismatch refuses before output publication.

```sh
.venv/bin/python re/CadCampaign20261204/FusionActTail/ProcessChecks.py \
  --root /private/tmp/KitCadCampaign20261204-1144 \
  --reader-root /private/tmp/KitFusionHoleReader501af20261204 \
  --pins re/CadCampaign20261204/FusionActTail/Evidence/SourcePins.json \
  --output /private/tmp/KitFusionActRootProcessReviewNew
```

Four CLI process checks passed: a pinned repeat and refusals for changed reader pins, recorded facts and actual input bytes. Mutated test copies remain external and are never accepted or published. The separately launched repeat produced identical report bytes.

## Evidence and next experiment

[Evidence/Report.json](Evidence/Report.json) records every frame/member cursor, index boundary, complete stream reconstruction, pair width guard, hash-only suffix comparison and selected reflected member list. [Evidence/SourcePins.json](Evidence/SourcePins.json) binds the executed source and all inputs/facts; [Evidence/Receipt.json](Evidence/Receipt.json) binds the report. [Evidence/ProcessChecks.json](Evidence/ProcessChecks.json) records the real process checks.

[NativeContrastPlan.md](NativeContrastPlan.md) and [CaptureContrast.py](CaptureContrast.py) prepare a minimal current/no-op/value-edit/restore/reopen sequence using pinned helpers and healthy controls. The root alone may dispatch it through the existing desktop actor, resource gate and exact process ownership protocol. This child has not executed it. It records public document/root names without cloud renaming or adding components.

Tail semantic ownership and permitted byte values remain unresolved. Strict Move edit acceptance remains refused, original bytes remain retained, no source field/default is widened and no writer or generative conversion acceptance is claimed. Semantic rules added, native calls and completed features remain zero.
