# Catalogue sample directory names consume the native path budget

## Expectation

Changing only a benchmark output directory name should preserve its selected native cases.

## Observed behavior

The public sample at `4d79810e3333fe0b1af69daad456ff0e9a176a89` used an output name longer than the previous samples. `PrepareBatch.CheckBatchPaths` rejected a generated archive path at or above 260 UTF-16 code units before launching SOLIDWORKS. Three bounded capture attempts retained empty native-attempt directories and failed traces in the controller object store. The whole public CLI child took 53.648 seconds, returned 1 and qualified no cases. Its owned command exit was confirmed.

## Workaround

Use a short fresh benchmark output path. Include the nested programme, catalogue, attempt, case and generated edit filename when budgeting paths. Keep the existing preflight rejection; do not remove or relax it to run a longer named sample. Preserve failed whole-command measurements separately from completed matched-case timing.
