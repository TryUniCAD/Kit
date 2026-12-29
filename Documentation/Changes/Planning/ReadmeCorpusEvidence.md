# Reader and writer evidence for the README

The [README](../../../README.md#feature-progress) reports file outcomes separately from [project classifications](ReadmeLiveProgress.md). A file can contain many features, and many files can exercise the same feature. Neither count gives a percentage of the product implemented.

## Reader replay on 28 December 2026

The [tested revision](https://github.com/TryUniCAD/Kit/tree/576a15f4730c3205636dbb505d6d1747455a7f17) used the same readers and automation as [main at the time](https://github.com/TryUniCAD/Kit/tree/ee8f304e29e6ce2247515595f522b4470f054c26). The [manifest](../../../re/automation/Corpus.json) pins inputs from `74a0bc353421c25f7a6c539897baadf593a05766`. The [scoreboard](../../../re/automation/ReadScoreboard.py) checked each blob against its SHA-256, requested B-rep and tessellation data and tried partial mode only after strict refusal.

| Input  | Files | Strict | Partial only | Refused | Strict with no reported gaps |
| ------ | ----: | -----: | -----------: | ------: | ---------------------------: |
| SLDPRT |    58 |     58 |            0 |       0 |                            0 |
| SLDASM |     6 |      3 |            2 |       1 |                            0 |
| F3D    |   713 |     22 |          675 |      16 |                           22 |
| F3Z    |     1 |      0 |            0 |       1 |                            0 |

No reader errors or evidence limits interrupted the run. The F3Z package used the research reader. All 61 strict SOLIDWORKS reads reported unresolved B-rep payloads. Of the 22 strict Fusion reads, 18 included a distance extrusion and four exercised diameter or radius dimensions. The last column excludes the permanent warning about independent inventory and native acceptance. The scoreboard cannot establish byte ownership or lossless conversion.

All 778 paths and input digests matched the [earlier replay](../Research/Automation/ReadScoreboard.md) at `00d863b95a15b40efd999cadd71c4741bf650393`. SOLIDWORKS totals held steady. Comparing the [earlier Fusion outcomes](https://github.com/TryUniCAD/Kit/blob/00d863b95a15b40efd999cadd71c4741bf650393/re/automation/FusionOutcomes.json) with the replay showed six moves from partial to strict and 708 unchanged outcomes. The six files were `distance_negative`, `distance_positive`, `new_body`, `symmetric_full`, `symmetric_half` and `two_sided`. All 714 replay outcomes matched the [current baseline](../../../re/automation/FusionOutcomes.json).

## Feature examples outside the table

The same reader replayed [18 Fusion discovery controls](../../../re/CadCampaign20261204/FusionNative/CurrentResearch/Corpus.json). Their digests are distinct from the main corpus. The [projection code](../../../src/convert/adapters/Fusion/Native/Projection/ProjectVendor.py) produced these results, matching the [recorded run](../../../re/CadHoleStrict20261205/Evidence/Composed/CorpusSummary.json).

| Operation              | Strict baseline output | Partial edits      |
| ---------------------- | ---------------------- | ------------------ |
| Flat-bottom blind hole | `BoundHole`            | Diameter and depth |
| Top-face offset        | `FaceOffset`           | Distance           |
| Body move              | `BoundMove`            | X displacement     |
| Body scale             | `BoundScale`           | Scale factor       |

Chamfer, mirror and both pattern types also required partial reads for all nine of their inputs. The total was four strict and 14 partial. None of these examples closes a whole feature family.

The [SOLIDWORKS sketch study](../Solidworks/Archive/Sketches/SavedSketchPatternRecords.md) covered 797 exposed saves from 167 recipes. Added slot, arc-length and pattern records let the parser finish 44 more saved `ResolvedFeatures` streams. The public documents stayed unchanged. This is a historical parser result, separate from the December 28 replay.

## Recorded native checks

These are prior native observations. The offline replay did not launch either application.

- The [SOLIDWORKS writer](../../../src/convert/adapters/solidworks/Core/Preparation/PlanPartWrite.py) requires a millimetre line loop on the Front Plane for a blind extrusion. The [native record](../../../re/solidworks/measurements/2026/SdkDefaultPartNative01.json) reports 240 numeric checks across the generated Skew and Step parts, including rebuilding, editing and reopening. Both generated file hashes match the [stream measurements](../../../re/solidworks/measurements/2026/SdkMeasuredStandaloneStream01.json). Assembly writing remains unsupported.
- The [Fusion adapter](../../../src/convert/adapters/Fusion/Bridge/EncodeDocument.py) restricts writing to supported inputs. The [Fusion 2706.1.17 record](../../../re/Fusion/LocalOracle/PublicAdapter/NativeAcceptance.json) reports opening, rebuilding, editing and reopening six examples covering a parameter, circle, rectangle, extrusion, cuboid and frustum. The four reader examples above have separate writing requirements.

## Reproduce the replay

Use Python 3.14 and a checkout of the tested revision with the pinned Git blobs available. Choose an unused output path.

```sh
uv run --locked python re/automation/ReadScoreboard.py --output /tmp/KitReadScoreboard
```

Inspect `Scoreboard.json` for per-file outcomes and unresolved areas. To replay the additional discovery controls from the same checkout, run the following separately.

```sh
uv run --locked python - <<'PY'
import json
import sys
from pathlib import Path

sys.path.insert(0, "re/automation")
from ReadScoreboard import FusionClassNames, ScoreAsset

manifest = Path("re/CadCampaign20261204/FusionNative/CurrentResearch/Corpus.json")
names = FusionClassNames()
for asset in json.loads(manifest.read_bytes())["assets"]:
    row = ScoreAsset(Path.cwd(), asset, names)
    print(row["path"], row.get("reader_mode", row["outcome"]), row.get("features"))
PY
```

## Planning check

Resolving the project access blocker exposed a [fixture assumption](../../Gotchas/Ci/Testing/PlanningBudgetFirstTask.md). The reviewer compatibility fixture now accepts a missing blocker in the copied register. The oversized input and budget checks keep their existing limits and assertions.

[PR #960](https://github.com/TryUniCAD/Kit/pull/960) merged at [`6368fb8249`](https://github.com/TryUniCAD/Kit/commit/6368fb8249b00bf30d5e8324dbed0e0de24b6351) on 29 December 2026 after [queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/52615950045).
The [project item](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=360471010) records completion of this measured report. The scheduled refresh and native qualification remain separate.
