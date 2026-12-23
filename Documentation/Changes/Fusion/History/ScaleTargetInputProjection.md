# Decode target-style Fusion scale inputs

The research Fusion reader now projects the campaign's saved body scales as `BoundScale` definitions with live parameter dependencies.
It resolves the selected origin, historical source body, final body geometry and saved ASM cache correspondence.
The scalar edit remains connected to its user parameter.

The old reader required ordinary selection markers for every scale body input.
The two new saved archives use the existing target-style selection branch.
`ScaleInputs.py` selects that strict branch from matching proxy markers.
It rejects arbitrary or inconsistent markers.
All existing proxy, descriptor, helper, support, source, scope, parameter and saved-body checks remain active.
Native graph class admission and strict document projection are unchanged.

Use the existing research reader with `strict=False` for inspection.
Use [the source-bound replay](../../../../re/CadCampaign20261204/FusionScaleSemantics/README.md) to compare the two measured native states.
The [reader guide](../../../Reference/Research/FusionResearchReader.md#saved-scale-semantic-evidence) distinguishes this result from strict qualification.

## Verification and limits

The two real archives passed 114 independent native semantic comparisons and repeat-decoding equality.
Their factor changes from `2` to `2.1` about the component origin.
The reconstructed volume changes from `64000` to `74088` mm³.
The reconstructed surface area changes from `11200` to `12348` mm².
Four malformed or inconsistent marker archives remain refused.
Six legacy scale archives and two existing refusal controls also passed.
See [the exact process evidence](../../../../re/CadCampaign20261204/FusionScaleSemantics/Evidence/ProcessChecks.json).

At the original input-projection stage, strict CLI decoding rejected the missing scale graph name and created no output.
The later [exact named schema publication](SavedScaleNamedSchema.md) records the next refusal.
The complete source document, same-family campaign holdouts, generative writing and native target conversion remain unqualified.
No feature is marked complete.
The [selection-marker gotcha](../../../Gotchas/Conversion/Fusion/History/ScaleTargetSelectionMarkers.md) records the failed assumption.
