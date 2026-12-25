# A shown sheet thickness is rounded

A sheet metal feature can show `Thickness` in the tree without storing it. The text has two decimals, so 1.2125 mm reads as 1.21 mm.

The record of a lofted bend also holds an unnamed length with the same starting value. That length keeps the old value after an edit, so do not use it.

The exact value is in `Contents/Config-0`, in the `moLengthParameter_c` named `Thickness`. All 333 retained saves with a shown thickness have exactly one. Accept it only when it rounds to the shown text.

See the [change record](../../../Changes/Solidworks/Archive/Features/SavedLearnedValues.md) for the evidence and limits.
