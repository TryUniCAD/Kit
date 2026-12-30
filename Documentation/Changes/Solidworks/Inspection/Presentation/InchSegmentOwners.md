# Resolve opposite inch offsets against a common construction line

The part reader automatically checks pairs of unresolved inch lengths on
a single rectangle. It requires a matching display and driver pair for
each name, a unique counted segment array and measured opposite edges
on either side of one construction line. Ambiguous pairs remain unresolved.
Native scalar provenance and the original operand indices remain available.

The [paired replay](../../../../../re/automation/Acceptance/InchSegments/Evidence.json)
at 406df14927 compared 58 parts and 65 component links. Only Piston Ring KF
changed. The two 1.27 mm lengths now reference distinct sides of the
rectangle and the same line. Its unresolved findings fell from 95 to 91.
The missing turbo assembly remains held.

Run `python re/automation/Acceptance/InchSegments/Challenge.py` from a
checkout containing the pinned research blob. The original, swapped
and unequal cases resolved and nine conflicting cases withheld both
bindings. Five generated process cases also exercised unequal lengths
and refusals. These controls do not establish native conversion acceptance.
