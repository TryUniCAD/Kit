# Through-all circular cut writer: fields and evidence

The writer makes two separate rectangle blocks and one through-all circular cut in the first block.
The constructors come from [PR #249](https://github.com/TryUniCAD/Kit/pull/249) at `856f8040b1`.
No saved part supplies bytes, templates or field values.

## Fields

| Stored value | Rule |
| --- | --- |
| Class | The first boss is `moExtrusion_c`. The second boss and the cut are `moICE_c` |
| `f810` | -1 for the first boss, 0 for the second boss, 1 for the cut |
| `f28` | The cut adds the flags `0x2`, `0x8`, `0x80` and `0x20000` |
| End type `f0c` | 1 for through all. No depth, draft or start display is stored |
| Direction `f8c` | 1 for a cut along the sketch normal |
| Body list `f528` | One `moAtom_c` for each boss. Its number `f140` starts at 101 |
| Selected body `f548` | One `moCompSolidBody_c` |
| `f108` in the selected body | The number of the feature that made the body |
| `refs` in the selected body | The number of that body, once |

The live reader and PR #249 describe `moCompSolidBody_c` separately. Both have the same order and width. Only the field names differ. The writer uses the reader names.

## Results

```sh
python -B re/tooling/sw2026/CheckThroughCutWriter.py
```

The table gives the results on Python 3.13.0 with zlib 1.3.1. Lengths are in millimetres.

| Part | Depths | Circle centre | Radius | SHA-256 starts | Native state |
| --- | --- | --- | ---: | --- | --- |
| `GeneratedTwoStockGraph01` | 12 and 10 | 21, 0 | 8 | `6eca4bed` | Exact measured file |
| `ThroughHoleOfflineGamma` | 13.625 and 31.875 | 5.125, -7.75 | 2.375 | `47d8fdf1` | **Pending** |
| `ThroughNotchOfflineDelta` | 6.75 and 18.25 | 3.125, 14.5 | 5.625 | `7e1b733c` | **Pending** |

Python 3.14.6 with zlib-ng makes the same streams and other files. Their native state is **pending**.

| Part | Bytes | SHA-256 starts |
| --- | ---: | --- |
| `GeneratedTwoStockGraph01` | 9,851 | `0766e335` |
| `ThroughHoleOfflineGamma` | 9,952 | `65278cae` |
| `ThroughNotchOfflineDelta` | 9,951 | `68224c43` |

All ten streams of the measured part equal its [recorded stream hashes](../measurements/2026/SdkMeasuredSelectedStock01.json).
In the [native receipt](../measurements/2026/TwoStockColdNative01.json), SOLIDWORKS opened the part, changed the second depth from 10 mm to 29 mm, saved it and opened it again.

## Limits

- The receipt has only one size, so the native state of the two new sizes is not known.
- The meaning of the flags in `f28` is not known. The writer sets them for every cut because the measured part has them.
