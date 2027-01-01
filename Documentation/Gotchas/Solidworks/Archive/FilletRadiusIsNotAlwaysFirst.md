# The fillet radius is not always the first dimension

The tree usually lists the radius of a fillet first. An asymmetric fillet has several dimensions, and `D1` can come later or first in different saves. A rule that takes the first dimension then gives the radius role to another one, and the exact stored value is not matched.

Use the dimension named `D1`. Its label in the record can lack the `R` prefix, because the feature type already says that it is a radius.

See the [change record](../../../Changes/Solidworks/Archive/Features/SavedLearnedValues.md) for the evidence and limits.
