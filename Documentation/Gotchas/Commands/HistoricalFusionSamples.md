# Historical Fusion samples have different qualification limits

## Expectation

A previous demonstration file might appear suitable for the current first conversion.

## Observed behavior

At [the checked base](https://github.com/TryUniCAD/Kit/commit/207bb542e8fe79c9f66c5ed56ad8907f68bf7a31), the strict reader refused [the older rectangle](../../../re/Fusion/LocalOracle/PublicAdapter/rectangle.f3d).
It reported that the native state was outside the qualified authored feature profile.
This observation applies to that archive.

The [sample cuboid](../../../re/Fusion/WriterMeasurement/edited.f3d) supports the [Kit JSON exercise](../../Tasks/FirstConversion.md).
Its [historical measurement](../../../re/Fusion/WriterMeasurement/README.md) cannot qualify native publication.
An accepted read does not qualify the reverse direction.

## Recovery

Use the named cuboid for the exercise. Keep the older archive unchanged.
For native output, check the [exact measurement requirements](../../Changes/Fusion/Adapter/NativeEvidence/FusionMeasuredPublication.md).
Stop if matching evidence is unavailable.
