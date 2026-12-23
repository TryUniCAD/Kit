# SOLIDWORKS thin dimension role inspection

A source-bound inspection records the actual D1/D5/D6 dimension-state fields in the campaign's 40 native thin archives. Matching-build getter and setter facts establish the internal driving-state value zero, distinct from the public API's driving value 2. D6 retains its source-owned driving role without inferring wall-mode activity or edit qualification.

[The new-stage packet](../../../../../../re/CadCampaign20261204/SolidWorksThinSemantics/Loader/ThinIntent/README.md) records the corrected role interpretation, native/source observations and a revised dedicated thin-feature proposal. [The enum gotcha](../../../../../Gotchas/Conversion/Solidworks/Readers/DimensionDriveStateUsesInternalEnum.md) records the refuted numeric comparison. No enum, adapter, neutral-model or writer change was made in this proposal stage.

The proposed `ThinExtrude` definition would reference actual live depth and both wall parameters directly, preserve the open line and three saved constraints, and require source-owned body proof. Ordinary extrusion schemas would remain unchanged. Production ownership, second-control activity, same-family holdouts and full native acceptance remain open. No CAD call, private fixture publication or writer output occurred.
