# SOLIDWORKS semantic repair handoff

The bounded reader repair passes 120 independently measured native archives. The parent campaign remains unfinished: zero fully decoded features, no native acceptance of Kit output and no delivery PR.

## Source

Working branch: `feat/cad-decoding-campaign-20261204-1144`. Base during verification: `32797e732f19658ae9aeb2e5c13068b8864ed8e6`. The source repair is intentionally uncommitted for root review. `SourcePins.json` seals the actual tested code bytes; `source_patch_pending_commit` remains true. Do not describe the base commit alone as containing the repair.

Owned production changes:

- `src/convert/adapters/solidworks/Core/Adapter.py`
- `src/convert/adapters/solidworks/Core/BossProjection.py`
- `src/convert/adapters/solidworks/Core/Native.py`
- `src/convert/adapters/solidworks/Core/BindBossDims.py` (new)
- `src/convert/adapters/solidworks/Resolved/BossEnd.py`
- `src/convert/adapters/solidworks/Resolved/BossEntry.py`
- `src/convert/adapters/solidworks/Resolved/ProfilePlane.py`
- `src/convert/adapters/solidworks/Resolved/ReadBossStart.py` (new)
- `tests/Convert/Solidworks/Core/Support/PrincipalSupportProofTests.py`

The temporary `SketchFields.py` prototype was removed completely. No root-owned planning register, controller, transport, native capture or Fusion file was changed.

## Result

The existing closed rectangle cursor now accepts the measured midplane end and type-5 dimensioned start records. It retains all existing pointer, map, datum, class, whole-feature and footer checks. This lets the existing terminal base-boss proof supply `create` for these inputs. It does not derive that operation from raw code zero alone.

The forward depth and start offset follow separate actual display/parameter owners. All 80 offset-start archives and 40 midplane archives now preserve native depth, signed offset, symmetry, reverse flag, first-body operation and analytic bounds. They include baseline A/B, driving edits, inch display, principal-plane and reverse-direction contrasts. These discovery inputs are not relabeled as held-outs.

The source-only frozen run covered all 268 admitted archives and 28 cases: 9,856 agreements and 535 retained mismatches. The only remaining mismatches within the two repaired scopes are 120 unavailable native-volume projections. Across the whole corpus, thin walls, two-direction extrusion, eight sketch-only body counts, volume, native-only retained records and complete acceptance remain explicit. All 268 still have unresolved evidence.

## Independent root verification

Run from the task checkout with an unused output path:

```sh
.venv/bin/python re/CadCampaign20261204/SolidWorksSemantics/Correlate.py \
  --reader-root /private/tmp/KitSwPinnedReader32797e73220261204 \
  --evidence-root /private/tmp/KitSwResume20261204 \
  --output /private/tmp/KitSwSemanticRootVerification20261204
```

This takes approximately two minutes and performs two public reader passes for every archive. The private snapshot contains all authored source/data dependencies because `open_document` eagerly imports other formats. It includes no Git metadata or vendor software. All 4,770 pinned source/data/receipt files and every imported repository module remain guarded. The original verified full report is `/private/tmp/KitSwSemanticCorrelationRepairedFrozen20261204/Report.json`, SHA-256 `ca623a59664e76422f65dee53eb5e3984248777d5a77d869e28f6475f98024f9`, 10,482,797 bytes. The tracked summaries retain the relevant observations without private paths.

Public real-archive compatibility and contradictory-axis checks:

```sh
.venv/bin/python -m pytest \
  tests/Convert/Integration/Solidworks/Reverse/ReverseReadTests.py \
  tests/Convert/Solidworks/Core/FirstBossOperation/FirstBossOperationTests.py \
  tests/Convert/Solidworks/Core/Support/PrincipalSupportProofTests.py \
  tests/Convert/Solidworks/Core/ConstrainedBossBrep/ConstrainedBossBrepTests.py -q
```

Result: 15 passed in 9.18 seconds. The existing negative principal-reference archive test now checks the top-axis contradiction as well as the right-axis contradiction, in both full and design-only public read modes.

Pyright 1.1.414 with `--pythonpath .venv/bin/python`: zero errors, warnings or information diagnostics across the nine changed production/test paths. Black passes. The two maintained Markdown pages pass Prettier 3.8.1. Steering passes the changed paths except two pre-existing `Native.py` SPL001 declarations (`ReadHeaderObjs` and `DecodeNative`); their ASTs are unchanged from the base. Exact commands and AST hashes are in `Evidence/LocalChecks.json`.

Three actual CLI process-boundary negative checks reject altered native bundle bytes, altered independent API truth and altered reader source, with nonzero exit and no output publication. `Evidence/ProcessChecks.json` retains their outcome and stream hashes.

## Publication and next ownership

No raw campaign native archive was copied to the repository. The decompressed inputs contain user/home-path strings in bookkeeping streams. They were not patched. A clean native fixture publication requires independently saved clean controls and native readback; no conditional skip/private-input dependency was added to the maintained suite.

Root owns code review, accepted source commit/readback, any final revision-bound rerun, central register/project synchronization, further native dispatch and the delivery PR. `Register.json` remains checking. The two repaired feature scopes remain In Progress pending held-outs, complete decoding and full CAD acceptance. No native jobs, commits, pushes or PRs were performed by this worker.
