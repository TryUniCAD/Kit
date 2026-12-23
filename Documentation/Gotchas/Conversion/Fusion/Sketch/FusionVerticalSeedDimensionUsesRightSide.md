# A vertical seed dimension can measure the right side

The campaign's rectangular seed has one origin coincidence and two driving dimensions. Its horizontal dimension measures the lower-left and lower-right points. Its vertical dimension measures the lower-right and upper-right points at a nonzero X coordinate. The native API reports the sketch underconstrained, and the saved graph contains no horizontal or vertical geometric rules.

The existing qualified rectangle reader expects both dimensions to include the origin-anchored corner and checks the vertical dimension at X zero. Applying that reader to this different seed therefore rejects valid saved dimension operands. Replacing the operand identities with the anchored corner or adding four axis rules would change the source design intent.

Reuse the existing broad semantic sketch reader, which validates each saved dimension's actual ordered operands, orientation, numeric parameter, driving state, annotation cache and observer links. Preserve exactly the one coincidence and two driving dimensions. Keep the existing qualified rectangle guards intact. [The seed projection contract](../../../../../re/CadCampaign20261204/FusionSeedSemantics/ProjectionContract.md) records 16 rectangular and two circular seed archives, their native measurements and all remaining qualification gates.
