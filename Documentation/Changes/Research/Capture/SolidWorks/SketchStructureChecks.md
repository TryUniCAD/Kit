# Sketch structure checks

The registry `structure` stage held some sketches that the reader decodes correctly, because the check could not compare them. It now compares them with the native measurements. No comparison was removed.

| Held before | Compared now |
| --- | --- |
| Every 3D sketch | Both ends and the construction state of each line, in model coordinates, and the exact number of lines |
| `sk-circular-pattern` | Every native relation, the pattern count, and a turn of one step about the decoded centre |
| `sk-rectangle-circles-independent`, `sk-rectangle-circles-lines` | Every native relation, and no decoded pattern |
| `parabola-focus-3` | The arc length, against the recorded native curve samples when `GetLength` differs |

## Rules

- A 3D sketch is compared only when all its native curves are lines and the reader places every entity. Anything else stays held.
- Every native relation needs its own decoded relation with the same type and the same operands. A missing or extra relation holds the recipe.
- The native count relation must name two circles that the reader links as pattern members.
- A reader without a relation list keeps the pattern recipes held.
- `sk-linear-pattern` has its own [comparison](LinearPatternRelationCheck.md), because its relations come with a step and direction and not with the complete list.

The pattern hold was waiting for a decoded subtype, operands and a complete list, as [pattern evidence](PatternEvidence.md) describes. The reader change that publishes them is a separate pull request, and this check needs it.

## Parabola length

The old limit compared the exact length with `GetLength` to 0.000001 mm. `GetLength` itself is off by 0.0000011 mm for a focal length of 3 mm. The capture gate already accepts such a value when 48 recorded samples of the native curve give the exact length. The check now uses the same function. See [the gotcha](../../../../Gotchas/Research/Recipes/Readback/ParabolaLengthApproximation.md).

## Evidence

All 199 frozen recipes except the reserved one were replayed.

| Reader | Checks | `read` | `qualified` | `partial` |
| --- | --- | ---: | ---: | ---: |
| Live | Live | 114 | 66 | 19 |
| Live | New | 114 | 66 | 19 |
| New | New | 126 | 66 | 7 |

No recipe or field got worse. With the live reader only the reason of three pattern holds changes.

One value was changed at a time in saves of five recipes: end points of 3D lines, points of parabolas, the pattern count, and relation operands of the circular pattern. The check held each one. A changed relation operand in a parabola or 3D sketch save goes unnoticed, because no relation list is compared there.

## Limits

All captures are exposed training evidence. A passing recipe is not native acceptance or lossless conversion. SOLIDWORKS was not started.

`surface-cut` and `split-line-projected` stay partial. SOLIDWORKS lists the sketch and plane behind the cutting surface as parents of `surface-cut`. It does not do so for 24 other features in these captures that use a planar surface, so the check was left as it was.

Relation operands need both an id and a kind. See [the gotcha](../../../../Gotchas/Research/Recipes/Readback/SketchIdsRepeatAcrossKinds.md).
