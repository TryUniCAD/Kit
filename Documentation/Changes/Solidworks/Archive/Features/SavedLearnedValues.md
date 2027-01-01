# Saved values the capture registry could not learn

Five recipes in the capture registry stayed `partial` at their `learn` stage. For four of them no exact value from the reader followed the value that SOLIDWORKS reported. For the fifth, the sketch pattern relations were missing. This change reads the saved values.

## Public document

| Recipe | Before | Now |
| --- | --- | --- |
| `fillet-asymmetric` | The first radius `D1` kept the two decimals shown in the tree | `D1` has the stored value |
| `sm-lofted-bend` | `Thickness` kept the two decimals shown in the tree | `Thickness` has the stored value |
| `sm-rip` | No parameter | A `Gap` length |
| `surface-knit` | No parameter | A `KnitTolerance` length |
| `sk-linear-pattern` | No pattern relation | One `native_57` relation for each copy, on the seed and copied circle |

A pattern relation has the attribute `native_pattern`: subtype, both counts, direction, step, the index of its pattern and the multiplier of the copy.

## Rules

- **Fillet.** The tree can list `D1` after other dimensions. The dimension named `D1` is the radius. A radius known from the feature type may have a plain label in the record.
- **Thickness.** A feature that only shows the linked sheet thickness does not store it. The value comes from the one `moLengthParameter_c` named `Thickness` in `Contents/Config-0`. It must round to the shown text, and exactly one shown dimension may be linked.
- **Gap and knit tolerance.** The value has a fixed place before the end of the record. The end is known only for the last feature of the stream, so the value is published only there.
- **Pattern.** The typed walk now reads `sgLinearPattern` and `sgLinearPattCon`. Every operand must resolve to one drawn arc. If one does not, no pattern relation of that sketch is published. Only one direction is supported: a second count other than 1, a copy with a second scale other than 0, or a first scale that differs from its multiplier withholds the relations. In all 28 readable saves of the recipe these values are 1, 0 and equal. A pattern driven by an edge or by a count dimension is withheld too, because no save shows how it stores its direction or count.
- **Relation list.** The [relation list](SavedSketchShapes.md) of a sketch stays absent when it holds a linear pattern, so no relation appears in both places.

Raw record bytes stay in the document. The writer has no new support.

## Evidence

Field order and widths come from the serializers of the installed loader, build 34.4.1.1011. The captures were saved by the same build.

| Value | Saves compared with native truth | Exact |
| --- | ---: | ---: |
| Asymmetric fillet `D1` | 16 | 16 |
| Rip gap | 12 | 12 |
| Knit tolerance | 12 | 12 |
| Pattern relations, 3 in each save | 16 | 16 |

All 333 retained saves with a shown `Thickness` have exactly one such parameter, and it rounds to the shown text.

The reader was compared with base `bdc3710858` on 2,770 unique retained files. The reserved recipe and all revolve recipes were left out:

| Difference | Files |
| --- | ---: |
| Parameters unchanged | 2674 |
| `Thickness` exact, not rounded (`sm-lofted-bend`) | 63 |
| `D1` exact, not rounded (`fillet-asymmetric`) | 9 |
| `Gap` added (`sm-rip`) | 12 |
| `KnitTolerance` added (`surface-knit`) | 12 |
| Parameters lost, or files that stopped reading | 0 |

No existing value moved by more than 0.005 mm, which is the rounding of the shown text.

In the offline replay of 194 capture recipes, 67 are qualified and 62 were before. None is worse. `sk-linear-pattern` also needs the check change that compares the relations with native truth.

## Limits

All saves are exposed training evidence. This is not native acceptance, lossless conversion or writer support.

- A rip or knit followed by another feature publishes no length. Its record end is not proven.
- The minimum gap, the maximum gap and the six switches of a knit are checked but not published.
- No save covers a rip on several edges or on a cylinder, a knit of three surfaces, or a knit that merges or forms a solid.
- No save covers a pattern in two directions, along an edge, with a count dimension, or with a seed that is not an arc.

Gotchas: [shown values are rounded](../../../../Gotchas/Solidworks/Archive/ShownThicknessIsRounded.md), [fillet dimension order](../../../../Gotchas/Solidworks/Archive/FilletRadiusIsNotAlwaysFirst.md), [lengths missing from the tree](../../../../Gotchas/Solidworks/Archive/RipAndKnitLengthsAreNotInTheTree.md) and [pattern relations](../../../../Gotchas/Solidworks/Archive/PatternRelationsNameTheirPattern.md).
