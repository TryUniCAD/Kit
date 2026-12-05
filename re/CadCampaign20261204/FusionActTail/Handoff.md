# ACT tail research handoff

Task `CadCampaignFusionActTail` remains In Progress: the read-only existing-corpus audit passed, while tail semantic ownership and the root-controlled native contrast remain open. No production path, source input, prior Hole packet, strict Move guard or central planning record was changed. No native job, subagent, commit, push or PR was launched by this child.

## Exact findings

- 39 immutable inputs, 367 ACT records, 39 identical repeat audits
- Complete typed prefixes and complete ACT metadata/bulk re-emission match every original
- 118 retained tail bytes: 25×0, 10×2, 2×28, 1×26, 1×16
- 14 explicit source-related pairs have identical record censuses and unchanged widths for every non-name field, frame and record header
- Cumulative formula `newTailLen == priorTailLen + 2*(priorACTNameUtf16Units - newACTNameUtf16Units)` matches all 14 pairs with those guards
- Name-only formula without prior tail length matches 12/14 and fails both unchanged-name Plane pairs
- Exact current tail equals prior bulk suffix in only 2/13 nonempty comparisons; all six campaign edits and all four long-tail controls contradict that replay hypothesis
- Four real CLI process checks passed; the separately launched pinned repeat produced identical report bytes

The changed field is the actual `ACTComponentMetaType.name`, not a final-record string-count error. Campaign `(Unsaved)`→`Untitled` reduces nine UTF-16 units to eight and shifts every later record back two bytes at constant bulk length. Long controls reduce 22/22/21/16 units to eight. Plane reopen retains identical name length and extent while changing tail bytes.

These facts establish a bounded layout/capacity correlation, not an allocation or ignored-byte rule. The tail semantic owner/value domain remains unknown. No literal allowlist, fixed-zero rule, suffix replay, production relaxation or feature acceptance is added. Raw tail bytes are not published. Completed features remain zero.

## Bound source and evidence

| Artifact                      | SHA-256                                                            |
| ----------------------------- | ------------------------------------------------------------------ |
| `Evidence/Report.json`        | `4cd43696a43c923b51b4a86c01024426f8df80868cf6a7c2ab3d81341b7f3a8e` |
| `Evidence/SourcePins.json`    | `2db1e9e7a4b52e0a67c5ca32448dd6b5e69d24bb4d60523c3de03e44af309923` |
| `Evidence/ProcessChecks.json` | `ff7612fc460ec7d4acd7c346d72ee9eddd547c6ede59de68f230b40292fb1a02` |
| `AuditAct.py`                 | `38a819c225c12e9ee802cd6a69a31d8868be9236d1bec7cf5c1da323cb3519b7` |
| `Verify.py`                   | `8d3498edc8039673e3531ddecd5d6fc3b60632ded774439bfdc24a260fe1fa20` |
| `ProcessChecks.py`            | `32533ce93a4f8c971735829b3678d101ed0eff8efb5ddc4a4a95cc1483d37e58` |
| `CaptureContrast.py`          | `377f535f6cfdf50063e1ea4f069e9d0fdcfa09800ba3887b0dffe2bc3ef94dd1` |

Reader source is the accepted authored snapshot `/private/tmp/KitFusionHoleReader501af20261204`, from `git archive 501af185c4a3a3d8ab0086caa4307baf06a88760 src`. Its complete 4,779-file initial closure is checked against existing `SourceCustody.json`. The execution pins separately bind 2,655 imported modules/applicable Fusion data files, four research tools, 13 recorded-fact files and all 39 actual archives. This source is independent of active root/Move edits.

## Root reproduction

Run from `/private/tmp/KitCadCampaign20261204-1144`, using unused output names:

```sh
.venv/bin/python re/CadCampaign20261204/FusionActTail/Verify.py \
  --root /private/tmp/KitCadCampaign20261204-1144 \
  --reader-root /private/tmp/KitFusionHoleReader501af20261204 \
  --pins re/CadCampaign20261204/FusionActTail/Evidence/SourcePins.json \
  --output /private/tmp/KitFusionActIndependentNew
```

This completes in several seconds and should reproduce the exact report hash above.

```sh
.venv/bin/python re/CadCampaign20261204/FusionActTail/ProcessChecks.py \
  --root /private/tmp/KitCadCampaign20261204-1144 \
  --reader-root /private/tmp/KitFusionHoleReader501af20261204 \
  --pins re/CadCampaign20261204/FusionActTail/Evidence/SourcePins.json \
  --output /private/tmp/KitFusionActIndependentProcessesNew
```

Process checks cover a pinned repeat and changed source-pin/truth/input refusals before publication. Their temporary paths vary with output directory. Original inputs remain immutable; negative copies stay external.

## Native contrast ownership

[NativeContrastPlan.md](NativeContrastPlan.md) and the independently authored `CaptureContrast.py` are prepared for root review only. The root must admit the actual PID/creation identity, desktop actor, host, resource and source pins through its existing wrapper. The function additionally checks actual PID and empty-document ownership, pins four native helper files plus the known control and immutable Move baseline, exports only five new archives and closes only owned documents.

The planned sequence is current→same-expression no-op→+0.125 mm value edit→exact original expression/value restore→restore archive reopen. Every stage records public document/root names, current API values and existing full measurements; healthy controls bracket the sequence. No cloud names are mutated and no components are added. This child has only parsed/formatted the function module, never executed it. Native outputs must remain external pending privacy/data-hash review and independent comparison.

Black with `--config /dev/null --check` passed all four research Python files. Prettier 3.8.1 passed the maintained change/gotcha entries, README and native plan. Research-only files are exempt from production steering/type checks. No production or maintained test changed.

[ArtifactIndex.json](ArtifactIndex.json) lists all owned paths except itself. The only paths outside this new research folder are `Documentation/Changes/Research/Readers/FusionActTailCapacityAudit.md` and `Documentation/Gotchas/Conversion/Fusion/Records/ActComponentNameLengthChangesRetainedExtent.md`. All 17 paths in the prior Hole packet were rechecked unchanged.
