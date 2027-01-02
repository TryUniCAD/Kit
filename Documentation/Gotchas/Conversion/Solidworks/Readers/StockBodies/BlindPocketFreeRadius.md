# A free circle in a blind pocket has a seam and no driving radius

## Expectation

The circle visible in a generated sketch should always supply a radial dimension.
Subtracting the centre from the seam should always recover the original radius.

## Actual behavior

The general sketch projection on [the earlier construction revision](https://github.com/TryUniCAD/Kit/commit/34d31ed7f0a9042d993e313fd91fc7ca07e815aa) returned a radius relation without a parameter for SdkPocketFree.
That drawing has no centre fix or radial driver.
The typed sketch stores a centre and a point on the circumference.
Floating-point addition of the radius to a translated centre can lose precision.

## Workaround

Read the typed relations, dimension handles and display first.
Use the owned scalar for a driven radius and half the owned scalar for a diameter.
For a free circle, use the positive seam displacement and verify the resulting coordinates exactly.
Retain the native points and leave the profile unconstrained.
A matching seam establishes the stored shape without identifying the original free scalar bit pattern.

The [readback report](../../../../../../re/solidworks/measurements/2026/GeneratedPocketSolids01.json) records the three relation sets and their separate owners in both modes.
