# Straight slot driver precision

## Expectation

A preview stores the requested depth and computes the same extrusion from it. Projecting an oblique centre on two hosts should give identical geometry for subsequent document comparisons.

## Observed risks

The numeric style reader accepts integers and converts them to binary64. A slot of width 64 mm and spacing 32 mm can keep distinct edges even at a depth of 2⁵³ mm. Increasing the integer depth by one leaves the binary64 depth unchanged. Retaining the larger driver in the record would make the two values disagree. An anchor coordinate can lose a unit the same way.

The [documented cosine discrepancy](../../../Fusion/TSpline/PlatformTrigBits.md) affects an axis at 2π/3 radians. At 32 mm spacing the x coordinate is 32 times that cosine. A last-bit library difference can change the stored centre even with identical inputs. The earlier Windows exports compared two runtimes on one operating system.

## Handling

Reject any input that changes value when projected into binary64. Retain the supplied numeric types when the projection is exact. Use one fixed-precision sine and cosine calculation for centre placement and the independent rim endpoint checks. For an unrotated sketch plane the bounding box extends one radius beyond the centre extrema in x and y. Tilted native capsules retain the spatial extremum calculation.

The [SDK integration cases](../../../../../../tests/Convert/Solidworks/StraightSlots/SlotPreviewTests.py) cover the representable boundary, both integer refusals and an oblique centre. A cross-platform slot document comparison still requires separate evidence.
