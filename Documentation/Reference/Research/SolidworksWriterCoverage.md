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
The field lists on those branches are separate from the reader lists. They were compared only for ranks 1 to 6, 8 and 9.

## Ranked table

| Rank | Feature | Missing | Layout | Owner | Ids | Geometry | Native |
| ---: | --- | ---: | --- | --- | --- | --- | --- |
| 1 | Circle boss, Front Plane, forward, with a radius or diameter | 0 | [yes][written] | [yes][circle-doc] | [yes][circle-doc] | [yes][circle-receipt] | [yes][circle-receipt], two exact parts |
| 2 | Full ellipse boss, Front Plane, forward | 0 | [yes][written] | [yes][ellipse-doc] | [yes][ellipse-doc] | [yes][ellipse-doc] | [yes][ellipse-receipt], two exact parts |
| 3 | Rectangle with width and height sizes, and a depth equation | 0 | [yes][written] | [yes][width-doc] | [yes][width-doc] | [yes][width-doc] | [yes][width-receipt], two exact parts |
| 4 | Through-all circular cut that selects one of two bodies | 0 | [yes][written] | [yes][cut-doc] | [yes][cut-doc] | [yes][cut-doc] | [yes][cut-receipt], one exact part |
| 5 | Edge chamfer with one or two distances | 0 | [yes][written] | [yes][chamfer-doc] | [yes][chamfer-doc] | [yes][chamfer-doc] | [yes][chamfer-receipt], two exact parts |
| 6 | Sweep of a circle along a quarter arc | 0 | [yes][written] | [yes][sweep-doc] | [yes][sweep-doc] | [yes][sweep-doc] | [yes][sweep-receipt], two exact parts |
| 7 | Reversed line-loop boss | 1 | [yes][reverse] | [yes][reverse] | [yes][reverse] | [yes][reverse] | [pending][reverse] |
| 8 | Reversed circle boss on the Top Plane | 1 | [yes][written] | [yes][circle-record] | [yes][circle-record] | [yes][circle-record] | [pending][circle-doc], two parts prepared |
| 9 | Open shell | 1 | [yes][written] | [yes][shell-doc] | [yes][shell-doc] | [yes][shell-doc] | [pending][shell-doc], five parts prepared |
| 10 | Offset plane | 1 | [yes][plane-layout] | [yes][offset-intent] | [yes][offset-ids] | [yes][offset-geometry], centred circular boss | [pending][offset-report] |
| 11 | Ring boss from two circles with one centre | 2 | [yes][written] | [yes][annular-geometry] | [yes][annular-values] | [part][annular-display], some display points differ in the last bits | unresolved |
| 12 | Simple sketch hole | 3 | [yes][holes] | [yes][holes] | unresolved | [part][hole-solids], explicit upper-face blind and through solids only | unresolved |
| 13 | Axis, coordinate system, point and three-point plane | 3 | [yes][datums] | [yes][datums] | [part][joined-axis], Top and Right | [part][joined-axis], finite axis on an origin plate | [pending][joined-axis], this axis only |
| 14 | Closed loop of lines and arcs | 4 | [yes][written] | [part][capsule-doc], two lines and two semicircles | [part][capsule-doc], four shared joins and two centres | [part][capsule-solid], analytic capsule only | unresolved |
| 15 | Boss that joins or cuts an existing body, other end types | 4 | [yes][extrudes] | [part][extrudes], some values were not detected when changed, [blind pocket depths][pocket-doc] | [part][cut-doc], one cut, an [offline rectangular join][joined-boss] and [single-stock blind pockets][pocket-doc] | [part][joined-solid], generated rectangular pair and [one blind circular pocket in rectangular stock][pocket-solids] | unresolved |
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

"Layout yes" for ranks 12 to 26 means that the typed walk reaches the end of the saves that were tested.
It does not mean that every field has a known meaning.
The linked reader pages give the exact limits.
All the saves that the reader used are training evidence.

Ranks 2 to 6 hold only for the exact parts in their receipts. Other sizes need their own measurement.

The [offset plane][offset-doc] moved from rank 11 to rank 10 after [solid readback][offset-geometry]. It reuses the saved plane layout with separate constructor checks. The [bound datum reader][plane-doc] covers a different source. The [three prior designs](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/solidworks/records/AggregateOffsetDatumDelivery2026.md) have [native evidence](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/solidworks/measurements/2026/ReferencePlaneBlindMethod01.json) for their own files. The 18 new candidates have different digests and remain outside the existing native batch.

## Features left out

- **Feature patterns.** A [local linear pattern](https://github.com/TryUniCAD/Kit/blob/4ae882fc96/re/solidworks/records/MeasuredLocalLinearPattern2026.md) was generated and measured on [#243]. The reader page still lists [feature patterns as a stop][tools].
  A port needs a reader definition for `moLPattern_c` first. The reader has none.
- **Revolves.** The original reader comparison [left the revolve recipes out][tools]. [Shared preparation](../../Changes/Solidworks/Construction/SharedPrincipalRevolves.md#evidence) now uses the `moRevolution_c` and `moRevEndSpec_c` rows from [#244] for generated records. The Right 75° and reversed Top 169° classic files match the earlier native measurements. The alternate compression matches the decoded streams only.
- **Original revolve saves remain open work.** All 60 reserved saves stayed closed. The new rows explicitly refuse saved-document decoding. The two disclosed designs give no new held-out credit. [#247] and [#248] retain separate evidence for other modes.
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
128 reader layouts with a `_c` name remain outside explicit writer registration.

Ranks 2 to 6 were made this way. The writer took the value rules from open pull requests and the field rows from the reader.
The results equal the measured files, so the separate field lists of those pull requests are not needed.
Ranks 8 and 9 were made the same way. The three recorded shells equal the offline record of [#252].
Ranks 7 to 10 still need native measurements for the listed generated designs.

## Update this page

Change a cell only when a file supports the new state.
Link the file and state its limit.
The measurements that are still needed are in the [request file](../../../re/solidworks/measurements/2026/PartWriterRequests.json).
The [batch guide](../../../re/solidworks/records/PartWriterNativeBatch2026.md) tells you how to measure them.

[written]: ../../../src/convert/adapters/solidworks/Archive/Bodies/Layouts/Resolved/Written/WrittenLayouts.py
[circle-doc]: ../../../re/solidworks/records/CircleBossWriter2026.md
[circle-receipt]: ../../../re/solidworks/measurements/2026/SdkCircleNative01.json
[circle-record]: https://github.com/TryUniCAD/Kit/blob/c0f28702d0/re/solidworks/records/SdkMeasuredCircleMain2026.md
[ellipse-doc]: ../../../re/solidworks/records/EllipseBossWriter2026.md
[ellipse-receipt]: ../../../re/solidworks/measurements/2026/SdkColdEllipseReceipt01.json
[width-doc]: ../../../re/solidworks/records/SizedRectangleWriter2026.md
[width-receipt]: ../../../re/solidworks/measurements/2026/SdkWidthDepthPreparationNative01.json
[pocket-solids]: ../../Changes/Solidworks/Inspection/Parts/Curves/GeneratedPocketSolids.md
[pocket-doc]: ../../Changes/Solidworks/Construction/SharedBlindPockets.md
[cut-doc]: ../../../re/solidworks/records/ThroughCutWriter2026.md
[cut-receipt]: ../../../re/solidworks/measurements/2026/TwoStockColdNative01.json
[chamfer-doc]: ../../../re/solidworks/records/ChamferWriter2026.md
[chamfer-receipt]: ../../../re/solidworks/measurements/2026/ChamferDistancePairDisclosedNative01.json
[sweep-doc]: ../../../re/solidworks/records/SweepWriter2026.md
[sweep-receipt]: ../../../re/solidworks/measurements/2026/SdkStandardSweepReceipt01.json
[shell-doc]: ../../../re/solidworks/records/OpenShellWriter2026.md
[reverse]: ../../Changes/Solidworks/Construction/SolidworksReverseBossPreparation.md
[annular-geometry]: ../../../re/solidworks/WriterResearch/AnnularBoss/SketchGeometry.md
[capsule-doc]: ../../Changes/Solidworks/Construction/SharedCapsuleBosses.md
[capsule-solid]: ../../Changes/Solidworks/Inspection/Parts/Curves/GeneratedCapsuleSolids.md
[annular-values]: ../../../re/solidworks/WriterResearch/AnnularBoss/RadialValues.md
[annular-display]: ../../../re/solidworks/WriterResearch/AnnularBoss/RadialPresentation.md
[plane-layout]: ../../../src/convert/adapters/solidworks/Archive/Bodies/Layouts/Resolved/Saved/PlaneSourceFields.py
[offset-intent]: ../../../src/convert/adapters/solidworks/Core/Preparation/OffsetPlane/ReadOffIntent.py
[offset-ids]: ../../Changes/Solidworks/Construction/SharedOffsetPlanes.md#identifiers
[offset-doc]: ../../Changes/Solidworks/Construction/SharedOffsetPlanes.md
[offset-geometry]: ../../Changes/Solidworks/Inspection/Parts/Curves/PrincipalOffsetSolids.md#evidence
[offset-report]: ../../../re/solidworks/measurements/2026/SharedOffsetPlanes01.json
[plane-doc]: ../../Changes/Solidworks/Inspection/Parts/SolidworksBoundOffsetPlane.md
[tools]: ../../Changes/Solidworks/Archive/Features/SavedFeatureTools.md
[hole-solids]: ../../Changes/Commands/Parts/SolidworksSimpleHoleSolids.md
[holes]: ../../Changes/Solidworks/Archive/Features/SavedHoleRecords.md
[extrudes]: ../../Changes/Solidworks/Archive/Features/SavedExtrudeRecords.md
[choices]: ../../Changes/Solidworks/Archive/Features/SavedFeatureChoices.md
[joined-axis]: ../../Changes/Solidworks/Construction/JoinedIntersectionAxis.md
[datums]: ../../Changes/Solidworks/Archive/Features/SavedReferenceGeometry.md
[shapes]: ../../Changes/Solidworks/Archive/Features/SavedSketchShapes.md
[learned]: ../../Changes/Solidworks/Archive/Features/SavedLearnedValues.md
[stops]: ../../Changes/Solidworks/Archive/Features/SavedReaderStops.md
[bodies]: ../../Changes/Solidworks/Archive/Features/SavedArchivedBodies.md
[curves]: ../../Changes/Solidworks/Archive/Features/SavedProjectedCurves.md
[angles]: ../../Changes/Solidworks/Inspection/Parts/LineAngles.md
[#237]: https://github.com/TryUniCAD/Kit/pull/237
[#243]: https://github.com/TryUniCAD/Kit/pull/243
[#244]: https://github.com/TryUniCAD/Kit/pull/244
[#246]: https://github.com/TryUniCAD/Kit/pull/246
[#247]: https://github.com/TryUniCAD/Kit/pull/247
[#248]: https://github.com/TryUniCAD/Kit/pull/248
[#252]: https://github.com/TryUniCAD/Kit/pull/252
[#254]: https://github.com/TryUniCAD/Kit/pull/254
[#258]: https://github.com/TryUniCAD/Kit/pull/258
[#259]: https://github.com/TryUniCAD/Kit/pull/259
[joined-boss]: ../../Changes/Solidworks/Construction/StandaloneJoinedBoss.md
[joined-solid]: ../../Changes/Solidworks/Inspection/Parts/Curves/GeneratedJoinedSolids.md
