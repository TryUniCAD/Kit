# The axis selection has two different f100 fields

The two plane wrappers of a generated intersection axis carry finite view geometry.
A matching snapshot alone cannot establish that the selection belongs to this part.

In the [writer](../../../../../../src/convert/adapters/solidworks/Archive/Construction/Datums/MakeHingePick.py), the outer `moPlaneRef_w.f100` contains a copy of the principal frame.
Follow `f58` to `moCompRefPlane_c`. Its `f100` is the direction number.
Its `ff0.f00` holds the feature identity. Resolve the actual local datum and check its canonical frame, name and component before exposing a selection.

The [reader](../../../../../../src/convert/adapters/solidworks/Core/TypedResolved/Joined/RecoverAxis.py) keeps Top before Right and checks the regenerated archive including the snapshots.
The [conflict cases](../../../../../../tests/Convert/Solidworks/JoinedAxisRead/HingeBreakTests.py) include a swapped pair of otherwise intact plane wrappers.
