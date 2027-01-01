# Open shell writer: fields and evidence

The writer makes one rectangle block and one inward shell that removes the end face of the block.
The constructors come from [PR #252](https://github.com/TryUniCAD/Kit/pull/252) at `80d2751243`.
Its separate field lists and its reader were not used. No saved part supplies bytes, templates or field values.

**SOLIDWORKS has not measured any of these files.** No receipt exists, so the writer publishes none of them.

## Fields

| Stored value | Rule |
| --- | --- |
| `f818` | Display of the wall `D1` |
| `f820` | 0. The meaning of other values is not known |
| `f828` | One `moCompFace_c` with the removed face |
| `f830`, `f838` | Empty lists |
| `f848` | One edge of the block |
| `f850` | Empty |
| `cmgr_f658` | 1. The features stream then has an empty body map |

The removed face has five surfaces: the end face first, and then the four side faces.
The number of the end face is 1. The start face, on the sketch plane, is 0.
Each surface also has the number and the creation time of the boss that made it.

## Reader definitions

The writer uses the reader rows for `moShell_c`, `moCompFace_c`, `moFaceRef_c` and `ThreeDRadiusDim_c`.

- `moFaceRef_c` named the record `moMultiMatchFaceData_c` without a definition. It is now an explicit stop. The reader also stopped there before.
- `ThreeDRadiusDim_c` had a branch that only served saved files. It now serves the reader and the writer.

## Results

```sh
python -B re/tooling/sw2026/CheckShellWriter.py
```

Lengths are in millimetres. The first file is for Python 3.13.0 with zlib 1.3.1. The second is for Python 3.14.6 with zlib-ng.

| Part | Depth | Wall | Bytes | SHA-256 starts | zlib-ng bytes | SHA-256 starts | Source |
| --- | ---: | ---: | ---: | --- | ---: | --- | --- |
| `OpenShellCalibration` | 28 | 2.8 | 8,885 | `84cc9032` | 10,268 | `11aafacd` | Same file as the record |
| `OpenShellTranslated` | 36 | 4.15 | 8,919 | `bf778bbd` | 10,297 | `71784b89` | Same file as the record |
| `OpenShellDistinct` | 23 | 1.875 | 8,914 | `df63c4c3` | 10,286 | `8afd3a21` | Same file as the record |
| `OpenShellOfflineGamma` | 9.625 | 1.0625 | 8,920 | `abf9a382` | 10,326 | `81212493` | New sizes and names |
| `OpenShellOfflineDelta` | 64.5 | 7.375 | 8,916 | `3c80e60c` | 10,316 | `090abfa5` | New sizes and names |

The first three parts equal the [generation record](../measurements/2026/GeneratedOpenShellArchives01.json) of PR #252, byte for byte.
That record is offline. It is not a native result.
The strict reader returned the same block, depth, wall and removed face for every part. The [full geometry readback](../../../Documentation/Changes/Solidworks/Inspection/Model/SolidworksGeneratedShellSolid.md) also retains the eleven faces through typed JSON.

## Limits

- The inward direction follows the constructor of PR #252. A native volume must confirm it.
- The eleven faces and their measures come from the offline design. Vendor agreement remains unverified.
