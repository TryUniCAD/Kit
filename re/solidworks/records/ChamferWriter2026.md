# Distance chamfer writer: fields and evidence

The writer makes one rectangle block and one chamfer on one straight edge.
The constructors come from [PR #240](https://github.com/TryUniCAD/Kit/pull/240) at `559f3b74d6`.
No saved part supplies bytes, templates or field values.
The reserved chamfer reports of that pull request were not opened.

## Fields

| Stored value | Rule |
| --- | --- |
| Mode `f8c0` | 18 for one distance, 2 for two distances |
| `f810` | Display of `D1` |
| `f820` | Display of `D3`. Empty for one distance |
| `f888` | One `moCompEdge_c` with the selected edge |
| `f8a8` | A second, separate copy of the same edge |
| `f880` | The two result surfaces, and the edge |
| `f538` | The body of the block. Its last modifier is now the chamfer |
| `cmgr_f658` | 1. The features stream then has an empty body map |

The edge record has four faces in this order: the face that sets the direction of `D1`, the other face on the edge, and the two faces at its ends.
`moEndFaceSurfIdRep_c` is a start face (0) or an end face (1). `moFromSktEntSurfIdRep_c` is a side face, and its number is the number of the sketch line.
Each face also has the number and the creation time of the boss that made it.

The live reader and PR #240 describe these classes separately. Order and width are the same. Some field names differ, and the writer uses the reader names.
The reader named an inline record `moEntRefDownstreamIdData_c` without a definition. It is now an explicit stop. No saved part in the tests has this record.

## Results

```sh
python -B re/tooling/sw2026/CheckChamferWriter.py
```

Lengths are in millimetres. The first table is for Python 3.13.0 with zlib 1.3.1.

| Part | Block depth | Distances | Bytes | SHA-256 starts | Native state |
| --- | ---: | --- | ---: | --- | --- |
| `EqualDistanceEdge` | 18.75 | 4.875 | 8,990 | `3d550644` | Exact measured file |
| `UnequalDistanceEdge` | 18.75 | 4.875 and 8.375 | 9,174 | `e4fdfc9b` | Exact measured file |
| `EqualChamferOfflineGamma` | 31.125 | 2.625 | 8,943 | `8a636c35` | **Pending** |
| `TwoChamferOfflineDelta` | 12.375 | 6.125 and 3.375 | 9,113 | `674f5190` | **Pending** |

Python 3.14.6 with zlib-ng makes the same streams and other files. Their native state is **pending**.

| Part | Bytes | SHA-256 starts |
| --- | ---: | --- |
| `EqualDistanceEdge` | 10,438 | `46fa242c` |
| `UnequalDistanceEdge` | 10,683 | `cc21d09d` |
| `EqualChamferOfflineGamma` | 10,378 | `aebf9cbf` |
| `TwoChamferOfflineDelta` | 10,626 | `fc147605` |

All ten streams of each measured part equal the [recorded stream hashes](../measurements/2026/ChamferDistancePairGenerated01.json).
In the [native receipt](../measurements/2026/ChamferDistancePairDisclosedNative01.json), SOLIDWORKS opened each part, changed its last distance, saved it and opened it again.

## Limits

- Both measured parts have the same side edge. The end edge in `TwoChamferOfflineDelta` has no public native result.
- The solid after the chamfer is not calculated here. The mass and the faces are not checked offline.
