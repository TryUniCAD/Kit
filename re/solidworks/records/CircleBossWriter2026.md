# Circle boss writer: fields and evidence

The writer makes one circle and one blind boss: forward on the Front Plane, or reversed on the Top Plane.
The constructors come from [PR #239](https://github.com/TryUniCAD/Kit/pull/239) at `c0f28702d0`.
This version takes its record layouts from the live reader instead of a second field list.
No saved part supplies bytes, templates or field values.

## Fields

| Stored value | Rule | Evidence |
| --- | --- | --- |
| Centre and seam points | Centre from the model. Seam at centre plus radius on the sketch X axis | [Sketch geometry](../WriterResearch/AnnularBoss/SketchGeometry.md) |
| Arc | Start and end use the same seam point. The centre point is separate | [Sketch geometry](../WriterResearch/AnnularBoss/SketchGeometry.md) |
| Driving size `sgCircleDim` | Code 3 is a radius, code 15 is a diameter. The value is the authored size in metres | [Radial values](../WriterResearch/AnnularBoss/RadialValues.md) |
| Fixed centre | Relation code 17, with one new handle to the centre point | [Fixed centre](../WriterResearch/AnnularBoss/FixedCentre.md) |
| Display parent `moDisplayRadialDim_c` | Leader, text point and cache values follow from the centre and the size | [Radial presentation](../WriterResearch/AnnularBoss/RadialPresentation.md) |
| Closed profile | One chain with the arc of the sketch | [Contour chains](../WriterResearch/AnnularBoss/ContourChains.md) |
| Boss, end and depth | Same constructors as the line-loop boss | [Blind boss records](../WriterResearch/AnnularBoss/BlindBossRecords.md) |

The linked pages studied a ring with two circles. The exact match below covers the one-circle use of the same rules.

## Results

`re/tooling/sw2026/CheckCircleWriter.py` runs offline in a few seconds:

```sh
python -B re/tooling/sw2026/CheckCircleWriter.py
```

The table gives the results on Python 3.13.0 with zlib 1.3.1.

| Part | Driver | Depth | SHA-256 starts | Native state |
| --- | --- | ---: | --- | --- |
| `SDK circle radius alpha` | radius 8.725 mm | 12.475 mm | `fac76de7` | Exact measured file |
| `SDK circle diameter beta` | diameter 22.95 mm | 17.825 mm | `62a07340` | Exact measured file |
| `Kit circle offline gamma` | diameter 14.3 mm | 6.35 mm | `9ca2395f` | **Pending** |
| `Kit circle reversed delta` | radius 6.15 mm | 21.7 mm | `ffaf381c` | **Pending** |
| `Kit circle reversed epsilon` | diameter 41.6 mm | 4.45 mm | `1cb64520` | **Pending** |

Each part was generated twice with identical bytes. Each part has ten streams.
The strict reader returned the same centre, radius, driver and depth for every part.
The first two parts equal the files in the [native receipt](../measurements/2026/SdkCircleNative01.json).
In that receipt, SOLIDWORKS 2026 SP05.2 edited both sizes, rebuilt, saved and reopened each part.
The receipt states that it is not a reserved test (`heldout_acceptance` is false).

Python 3.14.6 uses zlib-ng. All ten streams still match, but the compressed file differs.
That file is not measured, so the writer does not publish it with this receipt.

## Limits

- Only one circle with a fixed centre is supported, forward on the Front Plane or reversed on the Top Plane.
- The checks of the last three parts are offline readbacks. They are not native acceptance.
- The last two parts are reversed on the Top Plane. The receipt has no such part, so the writer prepares them and does not publish them.
- The [request file](../measurements/2026/PartWriterRequests.json) lists the measurements that are still needed.
