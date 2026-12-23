# Sparse catalogue planning requires Fusion study imports

## Expected behavior

A qualification-only SOLIDWORKS planner preparation does not start CAD or decode a document.
Its process checks should run from an isolated sparse checkout.

## Observed behavior

The shared catalogue startup imports `InferenceArchives` and `FusionCutExtentEvidence` before preparation.
Those modules import Python decoders from `re/Fusion/Study/` even for the SOLIDWORKS preparation path.
Omitting those tracked scripts caused `ModuleNotFoundError: No module named 'decode_basics'` in 17 planner checks.
The other 210 selected process checks passed.
No planner acceptance assertion was reached in the failed cases.

## Workaround and evidence

Include the tracked `re/Fusion/Study/*.py` scripts in the sparse patterns.
Keep the rest of the study assets excluded when they are unnecessary.
Run the affected planner process checks again without changing their assertions or launching CAD.
The [initial report](../../../re/automation/Acceptance/CatalogueBuilderIntegration/InitialSparseProcessReport.xml) preserves the failures.
The [integration change](../../Changes/Research/Builders/CatalogueBuilderIntegration.md) records the rerun and delivery limits.
