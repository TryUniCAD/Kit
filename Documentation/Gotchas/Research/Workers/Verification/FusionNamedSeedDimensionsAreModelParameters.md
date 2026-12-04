# Named Fusion seed dimensions remain model parameters

A parameter named `seed_width_mm` does not necessarily belong to `userParameters`. The campaign creates a driving sketch dimension and changes its parameter name. In the native mirror baseline, saved `Parameter` object 245 has `userName=seed_width_mm`, `isUserDefined=false`, expression `40 mm` and a live `DcDoubleParameter` backlink. The saved edit changes its current value to 42 mm.

Filtering named parameters to user-defined entries loses this driving dimension and falsely reports an ambiguous or missing mirror input. Resolve the saved parameter identity and binding, retain its actual seed owner, and preserve its expression and units. Do not invent mirror ownership or convert a model parameter into a user parameter based on its spelling.

The native API reader uses `allParameters.itemByName` for this input. The [saved semantic decoder](../../../../../re/CadCampaign20261204/FusionOperations/DecodeOperations.py) follows the model binding and the [mirror baseline/edit evidence](../../../../../re/CadCampaign20261204/FusionOperations/Evidence/SemanticReport.json) compares its current values to the independent native readbacks. Full seed-constraint and feature qualification remain separate.
