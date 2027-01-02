# Choose a file type and application version

## What changed

The [B01 matrix](../../Reference/Operations/SupportMatrix.md#vendor-versions-and-file-types) defines the first version target and current input and output limits for each family.
Use the [selection procedure](../../Tasks/SelectFormat.md) before choosing a route.
Check the file type first. For example, a measured SOLIDWORKS part does not establish assembly output.

## Evidence and limits

The source review used main [`207bb542e8`](https://github.com/TryUniCAD/Kit/commit/207bb542e8fe79c9f66c5ed56ad8907f68bf7a31).
It compared both accepted SOLIDWORKS measurement builds, the Fusion application report, the FreeCAD research witness, CATIA container metadata and the neutral schema default.
The [installed format check](../Commands/Discovery/FormatInventory.md) covers registration separately.
CATIA has no release-specific native qualification. NX, Creo, Rhino and AutoCAD have no production adapters.
The selected versions for those five families set test targets only.

The [SDK scopes](../../Planning/SdkScopes.json) retain the outstanding read, write and conversion obligations.
The [backlog](../../Maintenance/ConversionBacklog.md#b01-version-and-file-type-baseline) records ownership and verification.
No adapter, runtime version check or native acceptance result changed.
