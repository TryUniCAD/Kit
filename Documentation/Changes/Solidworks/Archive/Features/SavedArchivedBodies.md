# Archived bodies in saved sketch features

A saved sketch feature can embed a kernel body. In 34 measured saves of nine recipes, the one sketch placed on the seed body's face does. The saved reader now follows that body and the three records behind it:

- the archived body, with its lengths, kernel byte, marker and compressed chunks
- an array of 32 bit cells, one per edge reference in the measured saves
- a list of further bodies
- an optional second sketch transform

The body is **carried, not decoded**. The reader keeps its exact bytes with hashes of the stored and unpacked data. It reads no geometry from them. See [the archived body gotcha](../../../../Gotchas/Solidworks/Archive/ArchivedBodiesAreCarried.md).

## Refusals

The reader stops when:

- the two stored lengths disagree, or a length leaves the stream
- the kernel byte is not zero, or the 16 byte marker differs
- a chunk unpacks to more than 1 MiB, is stored in more than 2 MiB, or does not unpack to exactly its declared size
- all chunks together unpack to more than 256 MiB
- the final double zero is missing, only half present, or followed by other bytes
- the body holds no chunks, or has the length 1 that marks a skipped body
- a cell is not four bytes wide, or the cell array mode is not 1 or 2

The body and its records are admitted only on the saved source path. The cold path keeps its existing refusals. The writer has no action for an archived body and refuses it.

## Evidence

Field order, widths and size limits come from static analysis of the installed version 19000 loader. All 34 saves of nine recipes that stopped at this body now pass it. Each save holds one body in one chunk.

The sketch transform read in the same feature was compared with native measurements. In 26 saves the measured sketch points land on the decoded points within 1e-9 m. In the 14 `extrude-up-to` saves the whole transform agrees. The eight `pattern-mirror` and `wrap-emboss` saves have no comparable position.

This revision was compared with base `218701b09e` on 797 retained saves. The counts include the [hole](SavedHoleRecords.md) and [reference geometry](SavedReferenceGeometry.md) changes.

| Measure | Base | With earlier changes | This change |
| --- | ---: | ---: | ---: |
| Saves whose typed walk completes | 226 | 288 | 290 |
| Saves that completed before and now stop | | 0 | 0 |
| Saves whose public document changed | | 0 | 0 |

Only `sketch-on-face` (2 saves) completes. The other 32 saves pass the body and stop at a feature class that is still missing: `moICE_c`, `moEmboss_c`, `moHelix_c` or `moBlendCut_c`.

## Limits

All 797 saves are exposed training evidence. This is not held-out validation, native acceptance or writer support. A completed walk is not a decoded part.

No measurement covers the body, the cell values or the second transform. Changing a cell value, the array growth value, the second transform or its flag was not detected. A further body never occurred, so that rule rests on the loader alone. The loader can also select an alternate body format, whose layout is not derived. No measured save needed it.
