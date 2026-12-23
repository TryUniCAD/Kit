# SOLIDWORKS axis coordinates are reference parameters

## Expectation

The Registry structure check can use a numeric reader parameter as evidence
for an endpoint returned by `GetRefAxisParams`.

## Actual behavior

The pinned `RegistryQualification.Scalars` admits only driving parameters.
Resolved axis endpoints are reference parameters. A plane-intersection
axis, for example, has display endpoints whose positions follow the model
extent.

## Workaround

For an axis check, compare the complete ordered pair under
`solidworks.axis_geometry` with the native endpoint pair. For a pattern that
selects a datum, verify the source feature ID in the timeline and document
which sample provides the native identity evidence. Check spacing and count
through their existing dimension bindings. See the [reader change](../../../../Changes/Solidworks/Readers/ReferenceAxisCoordinates.md).
