# A selected face and its boundary can have different owners

## Expectation

Each feature ID in a saved face selection identifies a direct feature input.

## Actual behavior

The first surface row identifies the selected face. Later rows identify its boundary edges.
A selected chamfer face can contain boundary edges owned by the original boss.

## Workaround

Read the complete selection before using its first surface row to resolve the direct input.
Check the local component owner separately when the face supports a sketch.
See the [feature input evidence](../../../../../re/solidworks/records/FeatureInputOwnership.md).
