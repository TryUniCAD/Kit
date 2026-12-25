# Fill pattern definitions do not hold the pattern values

For a fill pattern with created seed cuts, `CreateFeature` keeps the default seed diameter whatever the definition says. `ModifyDefinition` returns true without changing the pattern. After reopening, the definition reports the default spacing instead of the real one.

Read and edit the driving dimensions of the feature instead, then compare the seed cut cylinders and the body volume. Set the seed cut type before the pattern arrays. Reading `FeaturesToPatternType` from a new definition before creation faults the call. This was observed in SOLIDWORKS 34.4.1. See [IFillPatternFeatureData](https://help.solidworks.com/2026/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IFillPatternFeatureData.html).
