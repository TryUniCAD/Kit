# Three-dimensional point flags can resemble line endpoints

## Expectation

A marker with two nonzero words at the planar line endpoint offset can be treated as a line candidate.

## Actual behavior

A counted three-dimensional point member can place the point flag `0x000e` at that offset, followed by three coordinate words. The generic marker classifier can therefore present a point as a line with a spurious endpoint. Some longer members contain class references that a fresh local archive cursor cannot resolve.

## Workaround

Require the enclosing counted point table and a complete point-member walk before exposing the coordinate observation. Keep its original bytes and native status. Leave unresolved references opaque until their class ownership is established. See [the bounded observations](../../../../Changes/Research/Readers/SolidWorks/Layout/CountedThreeDimensionalPointObservations.md).

In the current 15 longer candidates, two different class-reference tags appear at offsets 94 and 106. Existing generation-14000 loader traces assign class indexes within each document; they do not establish these candidates' class maps. Do not copy a class index from a different trace or assume both tags name the same class.
