# Provisional native ACT contrast analysis

This separate stage analyzes the root's five exact native exports from job `ad1f05caf46ac2d0797b653aaf7a2607`, process 29584, source `57e6d88bf245d9a201e895fd7aea25e36fca307a`, corrected module `75a1a2d106835897e0a6569b1544afbe7c7e22b141f580b81eca2e09b742672c`. The native capture report records five completed stages and healthy controls. Its SHA-256 is `d76cee709831fd24c98a20570ad0d529b0c0dad7765afbf94f8aa05efe395956`.

**Full corpus admission remains failed/pending.** The root's original postassessment failed with `KeyError('surface_area_mm2')`: the old capture helper did not expose that field. The failure is preserved and pinned. The root is obtaining independent area/pose measurements for these same bytes; this analysis does not weaken the assertion, infer missing area or promote the files into the original admitted corpus.

[InputScope.json](InputScope.json) binds all five export hashes, original Move input, capture report/receipt, failed assessment, source/module/control/process identity and public native names/current parameter values. Actual F3D files and raw native reports remain external pending privacy/data-hash review. Only sanitized facts and hash-bound analysis are stored here.

## Observed ACT facts

The original input plus five exports contain 60 ACT records. Every typed prefix, complete ACT metadata and complete bulk stream re-emits exactly. Each export retains bulk length 3,224, typed end 3,222 and two unqualified tail bytes.

All five adjacent comparisons satisfy the cumulative extent formula with unchanged widths of every non-name field, frame and record header. Only original→current changes the component name, from the source's nine UTF-16 units to eight. All later names/typed extents remain fixed.

| Stage                          | Native `dx_mm` expression | Native internal value | Tail hash group |
| ------------------------------ | ------------------------- | --------------------- | --------------- |
| Current                        | `10 mm`                   | 1.0                   | A               |
| Same-expression no-op          | `10 mm`                   | 1.0                   | A               |
| Value edit                     | `10.125 mm`               | 1.0125                | B               |
| Exact expression/value restore | `10 mm`                   | 1.0                   | B               |
| Restored archive reopened      | `10 mm`                   | 1.0                   | A               |

Group A is SHA-256 `96a296d224f285c67bee93c30f8a309157f0daa35dc5b87e410b78630a09cfc7`; group B is `b413f47d13ee2fe6c845b2ee141af81de858df4ec549a58b7970bb96645bc8d2`. Raw bytes are not published or admitted as literals.

Exact current tail equals prior bulk suffix only for current→no-op and edit→restore; it fails original→current, no-op→edit and restore→reopen. Thus the original current parameter value can correspond to either tail group, and an unchanged restored file can acquire another tail on reopen. No Boolean, dirty-state, padding or ignored-byte rule is inferred. The earlier arbitrary tail-value corpus remains applicable.

For all five exports, the actual segment-1 `ACTComponent.designComponent` resolves to the unique segment-0 `FusionComponent`; its saved name exactly equals the public native root-component name. Both public document/root names are `Untitled`. This closes the bounded name ownership comparison without using filenames as identity.

## Reproduce the provisional analysis

Use the existing accepted frozen authored SDK source. Select a new external output directory:

```sh
.venv/bin/python re/CadCampaign20261204/FusionActTail/NativeContrast/VerifyProvisional.py \
  --root /private/tmp/KitCadCampaign20261204-1144 \
  --reader-root /private/tmp/KitFusionHoleReader501af20261204 \
  --native-directory /private/tmp/KitFusionActContrastRunWindows20261204 \
  --pins re/CadCampaign20261204/FusionActTail/NativeContrast/Evidence/SourcePins.json \
  --output /private/tmp/KitActProvisionalRootReviewNew
```

The command retains the failed assessment and labels every outcome provisional. It checks all captured healthy-control observations and exact native receipt/source/process/file associations, then performs only offline ACT parsing/comparisons. It cannot admit these files or launch CAD.

```sh
.venv/bin/python re/CadCampaign20261204/FusionActTail/NativeContrast/ProcessChecks.py \
  --root /private/tmp/KitCadCampaign20261204-1144 \
  --reader-root /private/tmp/KitFusionHoleReader501af20261204 \
  --native-directory /private/tmp/KitFusionActContrastRunWindows20261204 \
  --pins re/CadCampaign20261204/FusionActTail/NativeContrast/Evidence/SourcePins.json \
  --output /private/tmp/KitActProvisionalRootProcessesNew
```

Four real CLI checks passed: pinned repeat, changed source-pin refusal, changed failed-assessment refusal and changed exported-byte refusal. The repeat report is byte-identical. Negative copies remain private in external temporary directories and are never accepted or published.

## Boundaries

[Evidence/ProvisionalReport.json](Evidence/ProvisionalReport.json), [Evidence/SourcePins.json](Evidence/SourcePins.json) and [Evidence/Receipt.json](Evidence/Receipt.json) bind all outcomes. The original 39-input packet and six-path Windows repair stage remain unchanged. The new five files are not added to that original corpus.

Independent full area/pose admission, tail semantic ownership/value domain, a generative byte rule and native conversion acceptance remain open. No production decoder, strict Move guard, writer or qualification metadata changes. Child native calls, fully admitted new corpus files, semantic rules added and completed features remain zero.
