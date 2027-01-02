# Identical lengths can have different depth owners

The [measured width and depth pair](../../../../re/solidworks/records/SizedRectangleWriter2026.md) has identical dimensions, locator and epoch. One part stores a driving depth. The other stores a local equation. Both the width and depth use the name D1 under different owners. Matching dimension names or numeric values alone loses that distinction.

Use the sketch and boss parameter references to find the drivers. In a projected part the original independent driver set includes the boss depth only when that original depth was driving. Preserve that set across edits. Validate the entire anchored profile before changing the role. During reconstruction restore the original role first, apply the recorded sizes and verify the full projection before admitting a separately measured target.

[Observed archive hashes and SDK usage](../../../Changes/Commands/Parts/SolidworksDepthLink.md#evidence) · [Integration cases](../../../../tests/Convert/Solidworks/PlainWriting/ColdEquation)
