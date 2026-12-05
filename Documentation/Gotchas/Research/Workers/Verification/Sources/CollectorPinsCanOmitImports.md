# Collector pins must include imported modules

## Expectation

An exact registered collector revision should contain every repository module that its collectors import.

## Observed behavior

The private transport pinned ten collector files at main `024d4a4e4e8b9c697923ea608a52da2f9d409433`.
Three SOLIDWORKS collectors import `NativeAcceptance.SolidWorksCom`, which the ten-file inventory omitted.
Registration verified every declared hash but did not prove that the modules could load.

## Workaround

Validate the complete repository import closure before native dispatch.
Register the eleven-file source set and verify imports from that exact directory.
Preserve legacy revisions and default collector files.
Keep exact inventory and hash admission checks enabled.

The [dependency audit](../../../../../../re/CadCampaign20261204/CollectorDependencyAudit.json) records the missing module and source hash.
Native acceptance still requires measurements, controls and editable-history verification.
