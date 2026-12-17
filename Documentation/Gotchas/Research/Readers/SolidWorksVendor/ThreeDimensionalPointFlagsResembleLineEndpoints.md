# Three-dimensional point flags can resemble line endpoints

## Expectation

A marker with two nonzero words at the planar line endpoint offset can be treated as a line candidate.

## Actual behavior

A counted three-dimensional point member can place the point flag `0x000e` at that offset, followed by three coordinate words. The generic marker classifier can therefore present a point as a line with a spurious endpoint. Some longer members contain class references that a fresh local archive cursor cannot resolve.

## Workaround

Require the enclosing counted point table and a complete point-member walk before exposing the coordinate observation. Keep its original bytes and native status. Leave unresolved references opaque until their class ownership is established. See [the bounded observations](../../../../Changes/Research/Readers/SolidWorks/Layout/CountedThreeDimensionalPointObservations.md).
