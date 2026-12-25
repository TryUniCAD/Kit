# Saved projected curves

The saved ResolvedFeatures reader now follows the projected curve feature `moRefCurve_c`, its `suObArray` face list and its `moWireEdgeIdRep_c` edge identities.

The feature stores one of three targets. A flag selects sketch onto sketch. Otherwise a nonempty face list selects faces, and a missing or empty list selects a plane.

The geometry of the curve is an [archived body](SavedArchivedBodies.md). It is **carried, not decoded**, so these saves are walked but the curve itself is not available.

Every record is admitted only on the saved source path at schema 1. The cold path keeps its existing refusals. The writer has no new support.

## Evidence

Field order, widths and the target rule come from static analysis of the installed version 19000 loader. All 18 saves of the nine `curve-project-*` recipes now complete. 348 checks agree: 240 against native measurements and 108 of internal consistency. In all 18 saves the feature name, the curve count, the parents and the reverse setting match. The source sketch, face count, face owner and end cap were measured only in `curve-project-face`.

This revision was compared with base `218701b09e` on 797 retained saves. The counts include the [hole](SavedHoleRecords.md), [reference geometry](SavedReferenceGeometry.md) and [archived body](SavedArchivedBodies.md) changes.

| Measure | Base | With earlier changes | This change |
| --- | ---: | ---: | ---: |
| Saves whose typed walk completes | 226 | 290 | 308 |
| Saves that completed before and now stop | | 0 | 0 |
| Saves whose public document changed | | 0 | 0 |

## Limits

All 797 saves are exposed training evidence. This is not held-out validation, native acceptance or writer support. A completed walk is not a decoded part.

The 18 saves hold one identical set of numbers in this feature. They differ only in names, planes and body bytes. No save covers:

- a reversed curve, a sketch onto sketch, a plane target, or a missing or empty face list
- more than one wire
- a filled `f870`, `f858` or `f878` reference. A `moCurveRef_w` in `f878` is refused.

Several fields have no confirmed meaning. See [the projected curve gotcha](../../../../Gotchas/Solidworks/Archive/ProjectedCurveFieldNames.md). `moCompositeCurve_c`, `mo3DSplineCurve_c` and `moHelix_c` use a different base class and stay refused.
