# Build-mode-none analysis lacks licensed COM type metadata

## Expected behavior

The installed-interop compiler resolves the catalogue capture interfaces and preserves explicit COM casts.
Static analysis should retain those interface conversions.

## Observed behavior

The first combined catalogue C# analysis used build mode `none` without proprietary interop assemblies.
It treated 42 source and destination types as the same unknown type and reported redundant conversions.
Removing these conversions would break the actual installed compiler contract.

## Workaround and limits

Route each conversion through an explicitly `object`-typed parameter before the original generic cast or safe reference operation.
Retain both conversion kinds, their original target types and every native API call.
Verify the complete capture through the installed-interop compiler without starting CAD.
Keep licensed assemblies outside the checkout.
Fresh static analysis remains required; compiler success does not establish native qualification.

See the [failed job](https://github.com/TryUniCAD/Kit/actions/runs/47581795297/job/145867879449) and [integration repair](../../../../../Changes/Research/Builders/CatalogueBuilderIntegration.md#current-head-c-analysis-repair).
