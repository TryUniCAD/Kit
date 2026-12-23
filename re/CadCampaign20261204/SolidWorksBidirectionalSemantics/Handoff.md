# Bidirectional SOLIDWORKS reader handoff

The new bounded reader repair passes all 30 admitted two-direction archives from three source cases. No feature or conversion is complete. Same-family hold-outs, retained native records and independently emitted-file acceptance remain open.

## Revision and ownership

Base: `de83a5cbcc75cc50dd616277f75a8352d0ae7c5b`. Branch: `feat/cad-decoding-campaign-20261204-1144`. The new source is uncommitted for root review. `SourcePins.json` seals the actual source bytes and explicitly records `source_patch_pending_commit = true`.

Nine production paths are owned by this repair:

- `Core/Adapter.py`
- `Core/BindBossDims.py`
- `Core/BossProjection.py`
- `Core/LengthAttrs.py` (new)
- `Core/Native.py`
- `Resolved/BossChooser.py`
- `Resolved/BossEnd.py`
- `Resolved/BossEntry.py`
- `Resolved/ReadBossStart.py`

All are under `src/convert/adapters/solidworks/`. The new maintained integration module is `tests/Convert/Integration/Solidworks/ExtentModes/ExtentModeGuardTests.py`. No controller, transport, native capture, Fusion or central planning file was changed.

## Closed branch

The complete rectangle cursor binds cap order `(1, 0)` to single-end word zero and two blind end codes. The ordinary `(0, 1)` single-ended branch and all old caller defaults remain unchanged. The new branch requires a sketch-plane start. Cap file/feature/clock ownership, repeated object aliases, class/map framing and whole-stream closure remain checked. Duplicate caps or contradictory cap/mode combinations cannot establish the complete terminal-boss proof.

The two real display owners supply distinct live length parameters. Both public parameters receive the actual binary64 SI values and source offsets. The primary and secondary lengths are represented separately, including the exact 6.825 mm secondary edit. The existing terminal first-body proof supplies `create`. Both direction reversals and both cap positions are preserved.

`LengthAttrs.py` owns existing length/start/end metadata plus the secondary fields because adding these fields took the prior central declaration over its logical-line limit. It does not change the existing length metadata values.

## Evidence and independent root command

```sh
.venv/bin/python re/CadCampaign20261204/SolidWorksBidirectionalSemantics/Verify.py \
  --reader-root /private/tmp/KitSwBidirectionalFinalReader20261204 \
  --evidence-root /private/tmp/KitSwResume20261204 \
  --output /private/tmp/KitSwBidirectionalRootVerification20261204
```

Use a new output directory. The private snapshot contains all authored source/data dependencies and no Git metadata or vendor software. Before/after source hashes and loaded-module closure guards remain active. Output is staged and only published after every owned parameter and geometry assertion passes.

The sanitized tracked `Evidence/Report.json` has SHA-256 `699117fe0835224ea832137d2f2b7ab2ee9857aa25465e79a0aed18b76e1c34b`, 1,141,375 bytes. It records:

- 30 verified native archives, three source cases and 12 driving edits
- 60 exact binary64 SI scalar/parameter-owner comparisons
- 990 agreeing design-only field comparisons, zero mismatches, and 30 volume observations explicitly `not_requested`
- 180 separate volume/centroid/bounds comparisons from the full SDK B-rep and an independently derived two-direction prism, all agreeing
- matching directed face rings for every independently derived prism and decoded native partition
- zero completed features and no native acceptance of Kit output

The derived prism uses the actual decoded rectangle/frame and limits `[-D2, D1]`, or `[-D1, D2]` under reversal. It is not fitted to native mass values. Its integrated geometric mass is checked independently. The older design-only correlation reports remain unchanged; their missing volume was an unrequested output, not proof of missing SDK geometry.

## Additional checks

```sh
.venv/bin/python -m pytest \
  tests/Convert/Integration/Solidworks/ExtentModes/ExtentModeGuardTests.py \
  tests/Convert/Integration/Solidworks/Reverse/ReverseReadTests.py \
  tests/Convert/Solidworks/Core/FirstBossOperation/FirstBossOperationTests.py \
  tests/Convert/Solidworks/Core/Support/PrincipalSupportProofTests.py \
  tests/Convert/Solidworks/Core/ConstrainedBossBrep/ConstrainedBossBrepTests.py -q
```

Result: 18 passed in 6.33 seconds. The three new cases run real native archive/component boundaries and cover duplicate caps, a swapped cap pair with a single-end flag, and a two-ended flag with the ordinary cap pair. They are discovered by the existing complete test suite.

Pyright 1.1.414 with the checkout interpreter: zero errors, warnings or information diagnostics across all ten changed production/test paths. Black and the changed maintained documentation's Prettier 3.8.1 checks pass. Steering passes the changed paths except the two unchanged pre-existing oversized `Native.py` declarations already recorded in the accepted prior stage.

Three actual verification CLI processes reject altered native bundle bytes, altered independent API truth and altered reader source, each with a nonzero exit and no published output. `Evidence/ProcessChecks.json` records those outcomes. The bounded native writer also refuses all 30 full SDK documents without mutating caller targets because the required offline native measurement receipt is absent; this preserves an existing gate and does not establish feature-specific writer support.

## Publication and next action

No private native CAD archive was published, byte-patched or launched in a vendor application. The campaign archives contain user/home-path strings in bookkeeping streams. Clean positive native fixtures for CI require a separate native save/readback. No private-input dependency or conditional skip was added to the maintained suite.

Root owns source review, accepted commit/readback, any final revision-bound rerun, central register/project synchronization and delivery. `Register.json` remains checking. Do not mark the two-direction feature or its parent campaign Done. No native jobs, commits, pushes or PRs were performed by this worker.
