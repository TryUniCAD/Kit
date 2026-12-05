# A single-body scale can return an empty selection roster

The first scale qualification expected `IScaleFeatureData.Bodies` and `GetBodiesCount` to name the generated SeedBody.
The exact installed build returned `[]` and integer `0` in all 38 observations, despite explicit body assignment.
These observations cover creation, edits, restoration and fresh saved reopen across four controlled factors.
The final body remained SeedBody with the requested scale geometry and SeedFeature dependency.
All four original native verdicts remain rejected.

The API documents Bodies as the selected-body array for multibody scaling.
This observation does not establish that zero universally means all bodies.
A name substitution or unconditional empty-roster acceptance would not prove source identity.

Retain the raw roster and add a separate witness while `AccessSelections` rolls the scale feature back.
Require one source body, no surface bodies, the original bounds and eight distinct generated block corners.
Require six planar faces belonging to the actual SeedFeature and exact body identity through `ISldWorks.IsSame`.
Require one-to-one face matching and the same selected body if an explicit roster is present.
The final scaled geometry, driving seed dimensions, typed owner and history checks still apply.
Old observations lack this witness and must remain rejected.
Fresh native measurement of the new witness remains pending.

Sources: [Bodies](https://help.solidworks.com/2011/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IScaleFeatureData~Bodies.html), [selection rollback](https://help.solidworks.com/2023/english/api/sldworksapi/SOLIDWORKS.Interop.sldworks~SOLIDWORKS.Interop.sldworks.IScaleFeatureData~AccessSelections.html), [IsSame](https://help.solidworks.com/2021/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISldWorks~IsSame.html), and [object equality 1](https://help.solidworks.com/2025/english/api/swconst/SolidWorks.Interop.swconst~SolidWorks.Interop.swconst.swObjectEquality.html?id=2.10.1.558).

[Retained process evidence](../../../../../../re/automation/Acceptance/CatalogueScaleBody/Scope/ProcessProof.json) records the source-bound failure and new strict refusal proof.
