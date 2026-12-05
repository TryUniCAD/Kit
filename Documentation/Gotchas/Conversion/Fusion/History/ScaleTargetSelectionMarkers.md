# Fusion scales can use target-style body selectors

## Expectation

Every scale body-selection proxy has ordinary repeated markers `01010000`.

## Actual behavior

Six legacy controls have those markers.
The campaign baseline and saved factor edit instead have repeated `04010000` markers.
They use the existing target-style body-selection serialization branch, although the operation remains a scale.
Both families retain proxy mode `4` and descriptor mode `8`.
Treating every scale selector as ordinary rejects a valid historical body input before its live factor and center can project.

The [source-bound evidence](../../../../../re/CadCampaign20261204/FusionScaleSemantics/README.md) identifies every input and semantic comparison.

## Workaround

Select the existing strict branch from the matching proxy markers.
Retain descriptor, helper, support, source-body, component-scope and saved-cache checks.
Reject arbitrary or inconsistent markers.
The branch choice does not change the feature operation or qualify the complete document.
See [the change entry](../../../../Changes/Fusion/History/ScaleTargetInputProjection.md) and [the research reader](../../../../Reference/Research/FusionResearchReader.md#saved-scale-semantic-evidence).
