# A cut reverse flag uses the inward sketch direction

## Expectation

The API's `ReverseDirection` value can be compared directly with the neutral extrusion's `reversed` value.

## Actual behavior

For the campaign P04 cuts, the API reports `reverse_direction=False`. The saved `moEndSpec_c.getDirection()` also stores zero. The neutral cut uses its face-sketch normal as `direction` and sets `reversed=True`, giving the inward physical vector. The earlier positive boss uses the same API flag but goes along its own sketch normal.

This difference holds in both measured XY and YZ frames. Treating equal flags as the required result would reverse the cut away from its selected body.

## Workaround

Decode the actual sketch frame and stored end specification. Compare world physical vectors in the operation's convention, then verify the resulting body. Keep API flags, stored flags and neutral orientation as separate evidence fields. Do not extend the bounded inward rule to unmeasured direction, face, draft or scope variants.

The [66-file report](../../../../../re/CadCampaign20261204/SolidWorksCutSemantics/Evidence/RepairedReport.json) records every actual frame, stored/API flag and physical vector, together with independent geometric comparisons. [Loader field authority](../../../../../re/solidworks/records/Serialize.md) identifies the stored reverse field and live depth owner.
