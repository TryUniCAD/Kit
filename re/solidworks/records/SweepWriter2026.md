# Quarter-arc sweep writer: fields and evidence

The writer makes one circle on the Right Plane, one quarter arc on the Front Plane, and one sweep.
The constructors come from [PR #238](https://github.com/TryUniCAD/Kit/pull/238) at `3c55f9f0b3`.
No saved part supplies bytes, templates or field values.

## Fields

| Stored value | Rule |
| --- | --- |
| `moSweep_c` | The sweep feature |
| `moCompProfile_c` | The path. It holds one `moGeneralCurveRef_w` for the arc |
| `moWireContact_c` | The contact with the path. It names the curve reference of the arc |
| `f820_*` | The flat options of the sweep |
| `has_body`, `body` | The curve reference of the section holds one body block. The writer generates it. A block copied from a save is refused. The path reference has no block |
| `Config-0-GhostPartition` | Generated wire bodies |
| Density | kg/m3, in the material record |

The live reader and PR #238 describe these classes separately. Order and width are the same. The writer uses the reader names.

## Results

```sh
python -B re/tooling/sw2026/CheckSweepWriter.py
```

Lengths are in millimetres and density is in kg/m3. The first table is for Python 3.13.0 with zlib 1.3.1.

| Part | Diameter | Path radius | Density | Bytes | SHA-256 starts | Native state |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| `SweepArcNear` | 8.642 | 28.703 | 1031.7 | 10,528 | `fd2aefd5` | Exact measured file |
| `SweepArcWide` | 11.426 | 41.297 | 1031.7 | 10,526 | `e5c75651` | Exact measured file |
| `SweepArcOfflineGamma` | 6.35 | 52.875 | 2710 | 10,511 | `d9690884` | **Pending** |
| `SweepArcOfflineDelta` | 17.25 | 33.5 | 7850 | 10,490 | `cc315762` | **Pending** |

Python 3.14.6 with zlib-ng makes other files. Their native state is **pending**.

| Part | Bytes | SHA-256 starts |
| --- | ---: | --- |
| `SweepArcNear` | 12,075 | `f59e0931` |
| `SweepArcWide` | 12,071 | `e4f9a235` |
| `SweepArcOfflineGamma` | 12,074 | `c59b7588` |
| `SweepArcOfflineDelta` | 12,051 | `ba0594cc` |

All 11 streams of each measured part equal the [recorded stream hashes](../measurements/2026/SdkStandardSweepStreams01.json) with zlib 1.3.1.
With zlib-ng, `Config-0-GhostPartition` and `Config-0-ResolvedFeatures` differ, because they contain a compressed body block.
The [native receipt](../measurements/2026/SdkStandardSweepReceipt01.json) gives the measured SOLIDWORKS steps.

## Limits

- Both measured parts use the same planes and the same density.
- The original writer check used design-only reads. The [strict SDK reader](../../../Documentation/Changes/Solidworks/Inspection/Model/SolidworksGeneratedSweepSolid.md) now derives the swept solid and compares mass and faces against both measured initial states.
