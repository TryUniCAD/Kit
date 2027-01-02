# Read a generated blind ring as an editable solid

B08-RingSolids adds SDK readback for the [generated two-loop part](../../../Construction/BlindRingPreparation.md).
Open the part with `convert.open_document(path)`. For bytes also supply
`source_format="solidworks.sldprt"`. Pass `include_brep=False` to read
the design without constructing a boundary representation.

The sketch keeps the construction point and one fixed relation. Two
separate radius constraints select whole circles. The inner loop comes
first in the profile. The extrusion owns D1 and creates the only body.
All three lengths are in millimetres. Recovery checks that each displayed
length converts back to the exact native metre value.

The full read uses the rectangular radial section to form two cylindrical
walls and two planar annuli. It retains the extrusion as the authoring step.
The body includes bounds, surface area, volume and the centroid under
`solidworks.body_centroid_mm`. There is no stored Parasolid payload to extract.

## Limits

The [cold profile](../../../../../Gotchas/Conversion/Solidworks/Readers/StockBodies/ColdRingWithoutSavedChains.md)
has one Front sketch, two concentric driven circles and one forward blind boss.
The reader compares the regenerated stream order and logical bytes before
returning editable data. A recognized ring with inconsistent evidence raises
a format error by default. With `strict=False`, it retains native feature
identities with a diagnostic and withholds the unproved design and body.
Saved annular profiles, arbitrary regions, native loading, rebuilds and
publication are outside this result.

## Evidence

At `eccd9b1eb5cb6070c43cd17c15bff5d3e5286db4`, [Windows Python 3.13.0](../../../../../../re/solidworks/measurements/2026/GeneratedRingReadClassic01.json)
and [Windows Python 3.14.6](../../../../../../re/solidworks/measurements/2026/GeneratedRingReadModern01.json)
read 16 generated archives from `aea33d6014ce24e44ebaf40e990926c81761e150`.
The 32 JSON exports preserved the centre, loop order, two radii and blind depth.
Every full body had one shell, four faces, four circular edges and eight
coedges. The maximum absolute discrepancies against the annulus formulas
were below 5e-13 mm³ for volume and 5e-13 mm² for area. The centroid agreed
exactly in each case. The [shared process cases](../../../../../../tests/Convert/Solidworks/RingRead)
also cover altered parameters, conflicting keywords and raw extraction.
No SOLIDWORKS session contributed to these measurements.

The [exact quotient case](../../../../../Gotchas/Conversion/Solidworks/Readers/StockBodies/RingQuotientPrecision.md) covers a 2⁻¹⁷ mm centre offset with and without solid reconstruction. The reader retains the finite unrounded value if it reproduces the stored word. The new cases await shared queue execution.
