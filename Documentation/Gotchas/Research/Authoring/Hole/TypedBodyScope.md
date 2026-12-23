# Simple-hole identity and affected-body scope require typed readback

Expectation: a simple hole's native type string is Hole and passing automatic
body selection during creation guarantees the same stored flag after creation.

Actual behavior: the official GetTypeName2 contract identifies ISimpleHoleFeatureData2
as SketchHole. The source823 records consistently show that identity and explicit
selection mode, not the initially assumed automatic flag. Those records do not
include an independently read affected-body roster.

Workaround: use the documented interface and exact SketchHole identity, explicitly
set FeatureScope true and AutoSelect false, assign the one generated SeedBody in
FeatureScopeBodies, then verify actual count/name with every measurement. Old
records without that witness remain unqualified; do not infer missing body data.

- [Official feature identity](https://help.solidworks.com/2022/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IFeature~GetTypeName2.html)
- [Selection mode](https://help.solidworks.com/2025/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISimpleHoleFeatureData2~AutoSelect.html)
- [Affected bodies](https://help.solidworks.com/2025/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISimpleHoleFeatureData2~FeatureScopeBodies.html)
