# The merge flag of the first boss is not a choice

Every extrusion saves `moEndSpec_c` +0x128, the merge flag. On `moExtrusion_c` and `moExtruThin_c`, the first boss, it can be 0 or 1 without any setting behind it, because there is no body to join. Cuts save 1.

Read it as the merge choice only on a `moICE_c` boss.

See the [change record](../../../Changes/Solidworks/Archive/Features/SavedFeatureChoices.md) for the evidence and limits.
