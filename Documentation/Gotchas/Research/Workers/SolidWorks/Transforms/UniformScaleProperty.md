# Uniform scaling uses a dimensionless dedicated property

A caller might read `ScaleX`, `ScaleY` and `ScaleZ` as three active uniform factors.
The official API specifies those properties for nonuniform scaling.
Uniform scaling uses `IScaleFeatureData.ScaleUniform` while `IsUniform` is true.
The factor is dimensionless, so metre conversion would change the requested model.

Use the uniform property for driving edits and readback.
Check the origin type, source-body roster and independent geometry separately.
Do not enforce guessed inactive axis defaults or treat compiler success as a native measurement.

Sources: [ScaleUniform](https://help.solidworks.com/2023/english/api/sldworksapi/SOLIDWORKS.Interop.sldworks~SOLIDWORKS.Interop.sldworks.IScaleFeatureData~ScaleUniform.html) and [ScaleX](https://help.solidworks.com/2027/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IScaleFeatureData~ScaleX.html).
