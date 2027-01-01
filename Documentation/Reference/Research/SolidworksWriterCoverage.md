# SOLIDWORKS part writer coverage

This page shows what the part writer still needs for each part feature that the reader follows.
The reader is `codex/live-reader` at [`439623a7`](https://github.com/TryUniCAD/Kit/commit/439623a7d7).
The format is `.SLDPRT` version 19000.
The [delivery plan](../../Maintenance/SolidworksReaderWriterPlan.md) gives the order of the milestones.

## How to read the table

Each feature has five needs:

- **Layout**: the order and width of each stored field are known.
- **Owner**: the meaning and the owner of each design value are known.
- **Ids**: the rules for new identifiers and references between records are known.
- **Geometry**: Kit can calculate the values that follow from the design, for example mass and display points.
- **Native**: SOLIDWORKS opened, edited, saved and reopened a part that Kit generated.

Each cell has one of these states:

- **yes**: the linked file has the evidence.
- **part**: the linked file covers some of the need.
- **pending**: Kit can generate the part, but SOLIDWORKS has not measured it.
- **unresolved**: no evidence was found.

"Missing" counts the needs that are not **yes**. The rank puts the lowest count first.
Features with the same number are in order of the work that remains.
Work on an open pull request counts as evidence, because it can be reused.
It is not in this branch and it is not accepted.
The field lists on those branches are separate from the reader lists. Nobody has compared the two.

## Ranked table

| Rank | Feature | Missing | Layout | Owner | Ids | Geometry | Native |
| ---: | --- | ---: | --- | --- | --- | --- | --- |
| 1 | Circle boss, Front Plane, forward, with a radius or diameter | 0 | [yes][written] | [yes][circle-doc] | [yes][circle-doc] | [yes][circle-receipt] | [yes][circle-receipt], two exact parts |
| 2 | Full ellipse boss, Front Plane, forward | 0 | [yes][tools] | [yes][ellipse-doc] | [yes][ellipse-doc] | [yes][ellipse-doc] | [yes][ellipse-receipt], [#237] |
| 3 | Rectangle with width and height sizes, and a depth equation | 0 | [yes][holes] | [yes][width-doc] | [yes][width-doc] | [yes][width-doc] | [yes][width-receipt], [#258] |
| 4 | Through-all circular cut that selects one of two bodies | 0 | [yes][extrudes] | [yes][cut-doc] | [yes][cut-doc] | [yes][cut-doc] | [yes][cut-receipt], [#249] |
| 5 | Edge chamfer with one or two distances | 0 | [yes][tools] | [yes][chamfer-doc] | [yes][chamfer-doc] | [yes][chamfer-doc] | [yes][chamfer-receipt], reserved cases passed, [#240] |
| 6 | Sweep of a circle along a quarter arc | 0 | [yes][choices] | [yes][sweep-doc] | [yes][sweep-doc] | [yes][sweep-doc] | [yes][sweep-receipt], [#238] |
| 7 | Reversed line-loop boss | 1 | [yes][reverse] | [yes][reverse] | [yes][reverse] | [yes][reverse] | [pending][reverse] |
| 8 | Reversed circle boss on the Top Plane | 1 | [yes][written] | [yes][circle-record] | [yes][circle-record] | [yes][circle-record] | [pending][circle-record], no receipt that can publish |
| 9 | Open shell | 1 | [yes][tools] | [yes][shell-doc] | [yes][shell-doc] | [yes][shell-doc] | [pending][shell-doc], [#252] |
| 10 | Ring boss from two circles with one centre | 2 | [yes][written] | [yes][annular-geometry] | [yes][annular-values] | [part][annular-display], some display points differ in the last bits | unresolved |
| 11 | Offset plane | 3 | [yes][plane-layout] | [yes][plane-doc] | unresolved | [part][plane-doc], frame only | unresolved |
| 12 | Simple sketch hole | 3 | [yes][holes] | [yes][holes] | unresolved | unresolved | unresolved |
| 13 | Axis, coordinate system, point and three-point plane | 3 | [yes][datums] | [yes][datums] | unresolved | unresolved | unresolved |
| 14 | Closed loop of lines and arcs | 4 | [yes][written] | [part][annular-geometry], full circles only | [part][annular-geometry], full circles only | unresolved | unresolved |
| 15 | Boss that joins or cuts an existing body, other end types | 4 | [yes][extrudes] | [part][extrudes], some values were not detected when changed | [part][cut-doc], one cut only | unresolved | unresolved |
| 16 | Angle and arc length sizes, symmetric relation | 4 | [yes][tools] | [part][angles], angles below 180 degrees | unresolved | unresolved | unresolved |
| 17 | Slot | 4 | [yes][tools] | [part][tools], width only | unresolved | unresolved | unresolved |
| 18 | Mirror body, split, and sweep twist | 4 | [yes][choices] | [part][choices], choices and twist only | unresolved | unresolved | unresolved |
| 19 | Circular and linear sketch patterns | 4 | [yes][shapes] | [part][learned], one direction and arc seeds | unresolved | unresolved | unresolved |
| 20 | Fillet | 4 | [yes][tools] | [part][learned], first radius only | unresolved | unresolved | unresolved |
| 21 | Combine, scale, dome, draft and wrap | 4 | [yes][tools] | [part][tools], most meanings unknown | unresolved | unresolved | unresolved |
| 22 | Move, delete, offset and rotate face; move and delete body | 4 | [yes][tools] | [part][tools], most meanings unknown | unresolved | unresolved | unresolved |
| 23 | Surfaces and thicken | 4 | [yes][tools] | [part][tools], most meanings unknown | unresolved | unresolved | unresolved |
| 24 | Parabola, 3D sketch lines, and curve through entered points | 4 | [yes][shapes] | [part][shapes], positions only | unresolved | unresolved | unresolved |
| 25 | Cosmetic thread, helix and spiral | 4 | [yes][stops] | [part][stops], depth, height, pitch and turns | unresolved | unresolved | unresolved |
| 26 | Sketch on a body face, and projected curve | 4 | [yes][bodies] | [part][curves], most meanings unknown | unresolved | [unresolved][bodies], the save holds a kernel body that Kit only carries | unresolved |

"Layout yes" for ranks 11 to 26 means that the typed walk reaches the end of the saves that were tested.
It does not mean that every field has a known meaning.
The linked reader pages give the exact limits.
All the saves that the reader used are training evidence.

Ranks 2 to 6 hold only for the exact parts in their receipts. Other sizes need their own measurement.

## Features left out

- **Feature patterns.** A [local linear pattern](https://github.com/TryUniCAD/Kit/blob/4ae882fc96/re/solidworks/records/MeasuredLocalLinearPattern2026.md) was generated and measured on [#243]. The reader page still lists [feature patterns as a stop][tools].
- **Revolves.** Measured writers exist on [#244], [#247] and [#248]. The reader comparison [left the revolve recipes out][tools], so this page makes no claim about the live reader.
- **Lofts, sheet metal and sketch splines.** The reader [still stops][tools] on some or all of these saves.
- **Imported solids.** [#246], [#254] and [#259] write geometry without an editable feature history.

## The automatic plan

"Automatic" means that a proven reader field definition feeds the writer.
A new feature then needs rules for its values. It does not need a second copy of its record layout.

1. The reader field list is the only definition. [`WrittenLayouts.py`][written] names the record classes that the writer may also use.
2. [`AdmitLayouts.py`](../../../src/convert/adapters/solidworks/Archive/Bodies/Layouts/Resolved/Written/AdmitLayouts.py) copies those rows and the inline rows that they need. It stops when the reader has no definition. It never replaces a row that the writer already used.
3. A child object class is not added automatically. It must be named, because each new object needs an identifier rule.
4. A field branch that only the reader uses stays behind `SavedBodyRules`. Remove that gate when a constructor supplies every value in the branch.
5. A planner reads the neutral model. It refuses any input that has no rule.
6. The same reader opens the result and compares each value.
7. A receipt from SOLIDWORKS releases only the exact file that was measured.

Steps 1 to 3, 6 and 7 are general. Steps 4 and 5 still need work for each feature.
168 record classes are in the reader tables and not in the writer tables.

For ranks 2 to 6, admit the reader rows, reuse the value rules from the open pull request, and compare the streams with the measured streams.
Drop the field lists of that pull request when the reader rows give the same bytes.

## Update this page

Change a cell only when a file supports the new state.
Link the file and state its limit.
The measurements that are still needed are in the [request file](../../../re/solidworks/measurements/2026/PartWriterRequests.json).

[written]: ../../../src/convert/adapters/solidworks/Archive/Bodies/Layouts/Resolved/Written/WrittenLayouts.py
[circle-doc]: ../../../re/solidworks/records/CircleBossWriter2026.md
[circle-receipt]: ../../../re/solidworks/measurements/2026/SdkCircleNative01.json
[circle-record]: https://github.com/TryUniCAD/Kit/blob/c0f28702d0/re/solidworks/records/SdkMeasuredCircleMain2026.md
[ellipse-doc]: https://github.com/TryUniCAD/Kit/blob/4936ee2140/Documentation/Changes/Solidworks/Construction/SolidworksMeasuredEllipseBoss.md
[ellipse-receipt]: https://github.com/TryUniCAD/Kit/blob/4936ee2140/re/solidworks/measurements/2026/SdkColdEllipseReceipt01.json
[width-doc]: https://github.com/TryUniCAD/Kit/blob/b5e1299c76/re/solidworks/records/MeasuredWidthDepthMain2026.md
[width-receipt]: https://github.com/TryUniCAD/Kit/blob/b5e1299c76/re/solidworks/measurements/2026/SdkWidthDepthPreparationNative01.json
[cut-doc]: https://github.com/TryUniCAD/Kit/blob/856f8040b1/Documentation/Changes/Solidworks/Construction/SolidworksMeasuredSelectedStock.md
[cut-receipt]: https://github.com/TryUniCAD/Kit/blob/856f8040b1/re/solidworks/measurements/2026/TwoStockColdNative01.json
[chamfer-doc]: https://github.com/TryUniCAD/Kit/blob/559f3b74d6/Documentation/Changes/Solidworks/Construction/SolidworksMeasuredDistanceChamfers.md
[chamfer-receipt]: https://github.com/TryUniCAD/Kit/blob/559f3b74d6/re/solidworks/measurements/2026/ChamferDistancePairHeldoutNative01.json
[sweep-doc]: https://github.com/TryUniCAD/Kit/blob/3c55f9f0b3/Documentation/Changes/Solidworks/Construction/SolidworksMeasuredSweep.md
[sweep-receipt]: https://github.com/TryUniCAD/Kit/blob/3c55f9f0b3/re/solidworks/measurements/2026/SdkStandardSweepReceipt01.json
[shell-doc]: https://github.com/TryUniCAD/Kit/blob/80d2751243/re/solidworks/records/OpenShellConstruction2026.md
[reverse]: ../../Changes/Solidworks/Construction/SolidworksReverseBossPreparation.md
[annular-geometry]: ../../../re/solidworks/WriterResearch/AnnularBoss/SketchGeometry.md
[annular-values]: ../../../re/solidworks/WriterResearch/AnnularBoss/RadialValues.md
[annular-display]: ../../../re/solidworks/WriterResearch/AnnularBoss/RadialPresentation.md
[plane-layout]: ../../../src/convert/adapters/solidworks/Archive/Bodies/Layouts/Resolved/ResolvedSchemas.py
[plane-doc]: ../../Changes/Solidworks/Inspection/Parts/SolidworksBoundOffsetPlane.md
[tools]: ../../Changes/Solidworks/Archive/Features/SavedFeatureTools.md
[holes]: ../../Changes/Solidworks/Archive/Features/SavedHoleRecords.md
[extrudes]: ../../Changes/Solidworks/Archive/Features/SavedExtrudeRecords.md
[choices]: ../../Changes/Solidworks/Archive/Features/SavedFeatureChoices.md
[datums]: ../../Changes/Solidworks/Archive/Features/SavedReferenceGeometry.md
[shapes]: ../../Changes/Solidworks/Archive/Features/SavedSketchShapes.md
[learned]: ../../Changes/Solidworks/Archive/Features/SavedLearnedValues.md
[stops]: ../../Changes/Solidworks/Archive/Features/SavedReaderStops.md
[bodies]: ../../Changes/Solidworks/Archive/Features/SavedArchivedBodies.md
[curves]: ../../Changes/Solidworks/Archive/Features/SavedProjectedCurves.md
[angles]: ../../Changes/Solidworks/Inspection/Parts/LineAngles.md
[#237]: https://github.com/TryUniCAD/Kit/pull/237
[#238]: https://github.com/TryUniCAD/Kit/pull/238
[#240]: https://github.com/TryUniCAD/Kit/pull/240
[#243]: https://github.com/TryUniCAD/Kit/pull/243
[#244]: https://github.com/TryUniCAD/Kit/pull/244
[#246]: https://github.com/TryUniCAD/Kit/pull/246
[#247]: https://github.com/TryUniCAD/Kit/pull/247
[#248]: https://github.com/TryUniCAD/Kit/pull/248
[#249]: https://github.com/TryUniCAD/Kit/pull/249
[#252]: https://github.com/TryUniCAD/Kit/pull/252
[#254]: https://github.com/TryUniCAD/Kit/pull/254
[#258]: https://github.com/TryUniCAD/Kit/pull/258
[#259]: https://github.com/TryUniCAD/Kit/pull/259
