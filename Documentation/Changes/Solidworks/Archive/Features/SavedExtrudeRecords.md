# Saved extrudes into an existing body

The saved ResolvedFeatures reader now follows two more records:

- `moICE_c`, the extrude that SOLIDWORKS writes when the part already has a body. It covers a boss and a cut.
- `moPlaneRef_w`, the end plane reference of an extrude that ends at a plane.

`moICE_c` uses the serializer of `moExtrusion_c` and adds no stored field. Both records are admitted only on the saved source path at schema 1. The cold writer path still refuses them.

## Evidence

Field order, widths and class versions come from static analysis of the installed version 19000 modules. The loader checks cover both records.

The test set is 797 retained saves of 167 feature recipes. On base `218701b09e` alone, this change completes no additional save:

| Measure                                  | Base | This change |
| ---------------------------------------- | ---: | ----------: |
| Saves whose typed walk completes         |  226 |         226 |
| Saves that completed before and now stop |      |           0 |
| Saves whose public document changed      |      |           0 |

Other missing records still stop the affected recipes:

- The three combine recipes and `delete-body` (8 saves) now pass `moICE_c`. They stop at `moEndFace3IntSurfIdRep_c`.
- `extrude-up-to` and four pattern recipes (22 saves) stop earlier, at `sgPntPntHorDist` or `sgPntPntVertDist`. They do not reach these records.

A private run supplied the missing records to this reader. In that run all 14 `extrude-up-to` saves completed. The other 16 saves stopped at a combine, delete body or pattern feature. All 490 comparisons with separate native measurements agreed. They cover these values:

- feature names, types and profile sketches
- end types, direction, merge, start type and depth dimensions of `extrude-up-to`
- the identity and position of the end plane
- seed depths, and the profile positions of the other recipes

The private records are not part of this change.

## Refused input

- End types 3 and 7, which read one more object
- An end reference to anything other than a component plane
- Start conditions other than the types that the reader already accepted

## Limits

All saves are exposed training evidence. This is not held-out validation, native acceptance or writer support. A completed walk shows that every byte has an owner. It does not show that the part is decoded. The public document does not expose these features.

The following values have a proven position and width, but altered values were not detected in any tested save:

- `f838` of the feature, including a value that is not a number
- the boss or cut flag `f810` when a boss was changed to a cut
- the single end, flip, normal cut and translate surface values, and the last integer, of the end specification
- the normal, the second point and the four plane numbers `fb0` to `fc8` of the plane reference
- the wrapper integers `f0c`, `f20` and `f38`

See [the extrude gotcha](../../../../Gotchas/Solidworks/Archive/ExtrudeClassDependsOnBody.md).
