# Sized rectangle writer: fields and evidence

The writer makes one rectangle on the Front Plane with a driving width and height, and one forward blind boss.
The constructors come from [PR #258](https://github.com/TryUniCAD/Kit/pull/258) at `b5e1299c76`.
No saved part supplies bytes, templates or field values.

## Fields

| Stored value | Rule |
| --- | --- |
| Width and height `sgPntPntDist` | Two entries in `val_g2`. Each links two corner points and one length in metres |
| Axis relations | Four entries in `log_g1`. Code 4 is horizontal, code 5 is vertical |
| Corner on the origin | One entry in `log_g2` with code 9. The other point is an external entity that links to the origin sketch |
| Equation `moRelation_c` | Full text, a left side and a right side, and a sequence number |
| Side `moRelEquationSide_c` | A list of tokens, the side text and a link back to the equation |
| Token | Text, colour, start, end and kind. Kind 0 is a size, 2 is a number, 3 is an operator |
| Size token `moRelDimension_c` | A wrapper `moDimRefWrapper_c` with the value and a copy of the size handle in the local part |

## Why the equation records are not a guess

The live reader had no field list for the equation records. Two independent sources give the same order and width:

- [`CutEqBody.py`](../../../src/convert/adapters/solidworks/Config/CutEqBody.py) and [`CutEqRefs.py`](../../../src/convert/adapters/solidworks/Config/CutEqRefs.py) read them in files that SOLIDWORKS saved.
- The measured part of PR #258 has them. SOLIDWORKS opened it, showed the equation, changed the width and got the correct new depth.

The new shared list reproduces that measured stream exactly.

## Results

```sh
python -B re/tooling/sw2026/CheckSizedWriter.py
```

The table gives the results on Python 3.13.0 with zlib 1.3.1. Lengths are in millimetres.

| Part | Width | Height | Depth | SHA-256 starts | Native state |
| --- | ---: | ---: | --- | --- | --- |
| `WidthDepthSameLocator04` | 39.125 | 17.375 | equation, 19.5625 | `5783b394` | Exact measured file |
| `WidthDepthSameLocator04` | 39.125 | 17.375 | driving, 19.5625 | `e1f2f33d` | Exact measured file |
| `WidthDepthOfflineGamma` | 52.75 | 23.625 | equation, 26.375 | `ba84d3d2` | **Pending** |
| `WidthHeightOfflineDelta` | 28.375 | 41.25 | driving, 9.125 | `89d36034` | **Pending** |

Each part was generated twice with identical bytes.
The check reads the sizes, owners, outline and equation with the public reader. It reads the relation codes, corners and equation text from the typed graph.
The [native receipt](../measurements/2026/SdkWidthDepthPreparationNative01.json) and its [stream hashes](../measurements/2026/SdkWidthDepthReview01.json) are unchanged.

## Limits

- Only the Front Plane, the forward direction, a corner on the origin and the equation "half of the width" are supported.
- The receipt states that no reserved input was read.
