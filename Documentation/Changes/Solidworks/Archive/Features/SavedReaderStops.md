# Saved reader stops

This change follows the reader stop reports for the SOLIDWORKS part reader. It adds the missing thread and helix records, and it uses decoded sketch tables to correct two facts in the public document.

## Records

The saved reader now follows:

- the thread holders `moCThreadRefEntHolder_c` and `moCThreadInstRefEntHolder_c` in `Config-0`
- the feature `moCosmeticThread_c`, with `moCThreadData_c`, `moCThreadCacheData_c`, `moCThreadInstanceId_c`, `moCylinderRef_w` and `ThreeDdiameterDim_c`
- the feature `moHelix_c`, for helices and spirals

Every record is admitted only on the saved source path at schema 1. The cold path keeps its existing refusals. The writer has no new support.

## Public document

- A sketch point that refers to `Point1@Origin` was published as a native `line` or `reference`. It is now a point with its owner feature, slot, id and position. The marker offset, native id, owner, slot and label must all agree with the decoded tables.
- A radius dimension on an arc had no target. It now names its arc. The dimension must own the operand, and its stored size must equal the size of the drawn arc.

Raw record bytes and raw operand codes stay in the document. Nothing is hidden.

The links use a sketch table only after the reader has finished that table. A later unsupported class does not remove them, because the reader reached it in step with the stream. Any other read error leaves the document as it was.

## Evidence

Field order, widths, class versions and version gates come from static analysis of the installed version 19000 loader.

This revision was compared with base `c59770a7ef` on 797 retained saves. The counts include the [hole](SavedHoleRecords.md), [reference geometry](SavedReferenceGeometry.md), [archived body](SavedArchivedBodies.md), [projected curve](SavedProjectedCurves.md) and [extrude](SavedExtrudeRecords.md) changes, which this branch carries. Those pages give numbers for other bases.

| Measure | Base | With carried changes | This change |
| --- | ---: | ---: | ---: |
| Saves whose typed walk completes | 226 | 322 | 332 |
| Saves that completed before and now stop | | 0 | 0 |
| Saves that stop earlier | | 0 | 0 |
| Saves whose public document changed | | 0 | 469 |

The 10 saves that this change adds are `cosmetic-thread-blind` (6), `curve-helix` (2) and `curve-spiral` (2).

All differences in the 469 documents were listed. They are 530 outer points, 27 arc sizes, and the document hash that follows from them.

Decoded values were compared with native measurements or with the value that the recipe set:

- the thread depth in 6 saves
- height, pitch and revolutions in 4 helix and spiral saves

## Altered bytes

One bit was changed at a time, in one save for each test.

| Bytes | Tried | Refused | Seen as a changed value | Unnoticed |
| --- | ---: | ---: | ---: | ---: |
| Thread records | 5937 | 1326 | 4611 | 0 |
| Helix record | 7475 | 1437 | 6038 | 0 |

The helix test covered every byte outside the carried curve body and every sixteenth byte inside it. "Seen as a changed value" means that the decoded record differs. It does not mean that the reader knows the value is wrong.

The same test was run on one outer point (456 bytes) and one arc size (211 bytes). A change dropped the link, changed it, stopped the read, or left it in place with different retained bytes. A position that differs from the point it refers to now drops the link. One weakness remains:

- 265 point bytes and 52 size bytes do not take part in the link checks, so a change there shows only in the retained bytes

## Limits

All 797 saves are exposed training evidence. This is not held-out validation, native acceptance, lossless conversion or writer support. A completed walk is not a decoded part, and threads and helices are not in the public document.

Most field meanings are unknown and keep their loader offsets as names. No save covers:

- a holder with a stored instance, stored thread placements, a thread cache, or a cylinder reference with an axis direction
- alternate archive conditions of a cosmetic thread, which are refused
- a tapered helix
- a helix with variable pitch, which is refused

An outer point was measured only for the part origin. Its position must equal the source point in sketch coordinates, so a reference between sketches with different frames stays unresolved. An arc size was measured only for a radius.

See the gotchas on [thread streams](../../../../Gotchas/Solidworks/Archive/CosmeticThreadsUseTwoStreams.md), [helix tapers](../../../../Gotchas/Solidworks/Archive/HelixTaperSizeIsConditional.md), [outer points](../../../../Gotchas/Solidworks/Archive/OuterPointsLookLikeLines.md) and [operand codes](../../../../Gotchas/Solidworks/Archive/SketchOperandCodesAreClassTags.md).
