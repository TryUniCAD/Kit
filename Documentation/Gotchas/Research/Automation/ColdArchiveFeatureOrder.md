# Cold archive timelines include datum records

## Expectation

The serial campaign initially treated `feature_timeline[0]` as the ordinary blind boss.

## Actual behavior

The public reader retains archive datum and presentation records before the boss.
Its first definition was `NativeFeatureDefinition`, which has no extrusion length.
Campaign preparation failed before native authoring or any test run started.

## Workaround and evidence

Use the existing research `EncoderRoundTrip.Solidworks.reconstruct` function before selecting the single supported modeled boss.
That function validates the cold source and produces the existing ordinary writer input.
Keep the original complete reader document and its qualification markers intact.

The failed preparation used revision `7366f69c98a35f3d496addcbc3bf0ba1d0a5ba08`.
The repaired campaign uses `a75f266caea2b99b35f10e45ba54d4489fab7281`.
See the [campaign change entry](../../../Changes/Research/Automation/SolidWorksSerialTen.md).
