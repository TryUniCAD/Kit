# Bound observations can disappear from comparison exports

A verified report and matching bundle can retain both owner IDs even when the comparison omits them. The source binder passes the full per-file observation, but the comparison selects individual fields. In a synthetic two-save replay on [#929](https://github.com/TryUniCAD/Kit/pull/929), both records disappeared at that selection step.

Read the [optional owner record](../../../../Changes/Research/Inference/SheetMetal/FlatPatternOwnerExport.md) from the comparison for the selected save. For historical comparisons, inspect the bound report for that same file. Leave missing observations unknown. The initial reopen and the fixed-face base flange cannot supply a missing per-save pair.
