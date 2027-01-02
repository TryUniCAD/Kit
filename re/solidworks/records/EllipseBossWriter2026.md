# Ellipse boss writer: fields and evidence

The writer makes one full ellipse on the Front Plane and one forward blind boss.
The constructors come from [PR #237](https://github.com/TryUniCAD/Kit/pull/237) at `4936ee2140`.
This version takes its record layouts from the live reader instead of a second field list.
No saved part supplies bytes, templates or field values.

## Fields

| Stored value | Rule |
| --- | --- |
| Centre point | Centre from the model, in metres |
| Major point | Centre plus the major radius along the unit major axis |
| Minor point | Centre plus the minor radius along the axis turned 90 degrees anticlockwise |
| Ellipse `sk.sgEllipse.Serialize` | Links to the three points. The start and the end use the same point |
| Handle `sgEllipseHandle` | One handle that the closed profile uses |
| Manager flag `f658` | 1. The feature stream then ends with an empty body map |
| Boss, end and depth | Same constructors as the line-loop boss |

The reader already had `f658`, the body map and the ellipse rows. The writer used none of them before.
Line-loop and circle parts keep `f658` at 0 and have no body map.

## Results

`re/tooling/sw2026/CheckEllipseWriter.py` runs offline in a few seconds:

```sh
python -B re/tooling/sw2026/CheckEllipseWriter.py
```

The table gives the results on Python 3.13.0 with zlib 1.3.1. Lengths are in millimetres.

| Part | Centre | Radii | Depth | SHA-256 starts | Native state |
| --- | --- | --- | ---: | --- | --- |
| `EllipseFrontA` | 18.25, -6.375 | 21.375, 8.875 | 13.125 | `d50a60ef` | Exact measured file |
| `EllipseFrontB` | -12.375, 9.125 | 17.625, 11.25 | 21.625 | `fe458bf7` | Exact measured file |
| `EllipseTranslated` | 70, 70 | 40, 30 | 15 | `06506e15` | **Pending** |

Each part was generated twice with identical bytes.
The strict reader returned the same centre, axis, radii and depth for every part. The largest relative difference is less than 1e-12.
The first two parts equal the files in the [native receipt](../measurements/2026/SdkColdEllipseReceipt01.json).
The [stream hashes](../measurements/2026/SdkScopedEllipse01.json) of the measured parts match for every stream.

## Limits

- Only the Front Plane, forward direction and one free ellipse are supported.
- The check of the third part is an offline readback. It is not native acceptance.
- The [request file](../measurements/2026/PartWriterRequests.json) lists the measurements that are still needed.
