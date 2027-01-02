# Lossless conversion of generated part families

The offline conversion checks cover seven generated SOLIDWORKS part families in addition to the [measured line loop](SolidworksMeasuredJson.md). The table lists the editable model dimensions for all eight families.

Public JSON export requires an exact rebuild of the source and native measurement evidence for that file. Of the 28 examples in the seven added families, 11 have retained measurements and 17 still await measurement, including every open shell. An offline round trip alone cannot authorize export.

| Family                                            | Driving dimensions that you can edit in JSON    |
| ------------------------------------------------- | ----------------------------------------------- |
| Line loop boss                                    | depth                                           |
| [Circle boss](../../Solidworks/Construction/SolidworksSharedCircleWriter.md) | radius or diameter, depth |
| Ellipse boss                                      | depth                                           |
| Sized rectangle, with or without a depth equation | width, height, and depth when it has no equation |
| Two stocks with a through cut                     | both stock depths                               |
| Distance chamfer                                  | stock depth, one or two setbacks                |
| Quarter-arc sweep                                 | section diameter, path radius, body density     |
| [Open shell](../../Solidworks/Construction/SolidworksSharedShell.md) | stock depth, wall |

## Behavior

- The offline check regenerates each supported example byte for byte. Public writing also requires measurement evidence for the requested result.
- The JSON holds the editable model only. It has no copy of the native file and no native records.
- The route rebuilds the source from the JSON alone and compares the complete result before it writes.
- A depth equation stays an equation. Its result follows the width.
- The [default reader](../../Solidworks/Inspection/Model/SolidworksGeneratedCutSolids.md) derives both solids of a generated two-stock cut part after checking every stream. Use `include_brep=False` for the design alone. Each body identifier uses its stored body number, for example `sldprt:body:101`. The cut selects the body of the first stock, and both stocks have the operation `create`.
- The JSON stores the original driving values in `solidworks.original_sizes`. It replaces `solidworks.original_depth_mm`. Export the part again if you have a JSON file with the old field.

See [saved sketch intent](SavedSketchIntent.md) for stock ownership and sketch anchor checks.

## Edit a dimension

Change every copy of the value: the parameter, the feature length and the sketch geometry. `SetPartSizes` in `convert.Commands.Qualified.SetPartSizes` does this for you.
Kit refuses a model in which the copies disagree.
Then give the native measurement of the edited result. Kit does not write an edited file without it.

## Evidence

[CheckPartConversion.py](../../../../re/tooling/sw2026/CheckPartConversion.py) runs offline and does not start SOLIDWORKS.

- 28 parts in seven families convert to JSON and back with identical bytes. 11 of these files were measured in SOLIDWORKS. 17 are **pending**. The line loop has its own [measured JSON tests](SolidworksMeasuredJson.md).
- Each driving dimension of each part was edited in JSON, rebuilt and read back. Kit refused to publish these edits because they have no measurement.
- One edit has a retained native measurement. It changes the section and path of sweep `SweepArcNear`. The result is equal to the measured file `SweepArcWide`.
- The two body boxes of the measured cut part are equal to the boxes in its native receipt, before and after the measured depth edit from 10 mm to 29 mm. Body identifiers do not change when a depth is edited.
- Fourteen altered cut parts keep the single fallback body. Examples are a swapped body number, stocks that touch, and a tool that divides the stock.
- Each family refuses altered metadata, a false source digest, a changed name, missing data and disagreeing values.

## Limits

- An offline readback is not native acceptance. Only a retained receipt sets `vendor_loadable` and `application_usable`.
- The route accepts only parts that Kit can write again exactly. It refuses other SOLIDWORKS files.
- Match the encoder to the measured file. Use [classic compression](../../Solidworks/Construction/SolidworksClassicDeflate.md) for stock zlib outputs or [quick compression](../../Solidworks/Construction/SolidworksQuickDeflate.md) for the corresponding zlib-ng outputs.
- The [strict reader](../../Solidworks/Inspection/Model/SolidworksGeneratedConicSolids.md) calculates the solid of a matching generated circle or full ellipse boss. It also derives [sized and chamfered solids](../../Solidworks/Inspection/Model/SolidworksGeneratedBlockSolids.md). The archive-free JSON route uses the editable design.
- A complete [quarter-arc sweep](../../Solidworks/Inspection/Model/SolidworksGeneratedSweepSolid.md) requires matching nested compression in both support streams. The reader derives the solid and its mass from the section, path and density.
- The reader reports two bodies for a cut part only when the stored body numbers and the sizes prove them. Otherwise it keeps [one fallback body](../../../Gotchas/Conversion/Solidworks/Readers/StockBodies/StoredMergeKeepsTwoBodies.md). It does not read suppression.
- Only parts with two stocks and one round through cut were checked. Files that SOLIDWORKS saved use another reader route, and that route did not change.
- The [strict reader](../../Solidworks/Inspection/Model/SolidworksGeneratedShellSolid.md) can derive the eleven faces of an exact generated open shell. No open shell part has a native measurement. Kit rebuilds these parts from JSON offline, but does not publish them.

See the [conversion record](../../../../re/solidworks/records/PartConversion2026.md).
