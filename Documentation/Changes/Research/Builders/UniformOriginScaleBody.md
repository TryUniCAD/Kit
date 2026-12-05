# Uniform origin scale-body catalogue builder

The written `scale-body` recipe has a qualification-only SOLIDWORKS research builder.
Its target is `family:bodytransform:scale`.
The generated seed is a 40 x 20 x 10 mm block with a live sketch and three driving dimensions.
The default factor 2 produces the independent prediction of 64000 mm3.

## Behavior and usage

Use `CatalogueScaleBody/Cases.json` with the existing catalogue pipeline and `--capture-mode qualification`.
The proposed factor range is 1.25 to 3, with controls 1.25, 2, 2.375 and 3.
This provisional research range keeps the written material-adding effect and excludes identity, shrinking and degenerate scaling.
The written row has no edit value.
The existing deterministic edit generator supplies a distinct legal factor, followed by restoration and fresh owner reopen.
Baseline and inch display modes use the same dimensionless native factor.

The builder creates a typed `Scale` feature through `InsertScale`.
It explicitly binds the unique SeedBody through `IScaleFeatureData.Bodies` under selection access.
Typed witnesses retain origin type 1, uniform mode, `ScaleUniform`, the one-body roster and coordinate-system absence.
The strict verifier also requires healthy history, live seed dimensions and exact feature dependencies.
No inactive nonuniform axis value is treated as an active uniform factor.

Independent geometry requires volume `8000*f^3`, centre of mass `[20*f,10*f,5*f]`, and bounds `[0,0,0]` to `[40*f,20*f,10*f]`.
Nonuniform scaling, centroid and coordinate-system origins, other seeds and factor domains remain unsupported.
Discovery, holdout promotion, portable semantics, writing and product acceptance remain unqualified.

## Verification

The installed-interop compiler, unique-body selector and eight compiled-entrypoint refusals passed three process checks in 10.17 seconds.
The shared selection recorded 210 passes and two temporary-root setup failures in 323.23 seconds.
With matching process-local D temporary roots, those two cases passed in 13.01 seconds.
All 212 selected shared cases therefore have passing evidence, while the initial failed receipts remain retained.
An earlier missing output-parent setup failure also remains recorded.
No runtime code changed between these executions.
Native source8e subsequently verified four controls; all four decodes remain unresolved.
The [source-bound native evidence](../../../../re/automation/Acceptance/CatalogueScaleBody/NativeEvidence.md) retains the original rejection, repair, owned force stops and narrow-delivery limits.
See [process evidence](../../../../re/automation/Acceptance/CatalogueScaleBody/ProcessProof.json) and the [temporary-root rule](../../../Gotchas/Ci/Commands/SessionScratchRoot.md).
Tests use the existing shared merge-queue suite, without a new runner or workflow.
Native acceptance requires parent-owned creation, edit, restoration, fresh reopen and healthy bracketing controls.

## API authority

- [InsertScale](https://help.solidworks.com/2023/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IFeatureManager~InsertScale.html): short type, uniform flag and dimensionless factor arguments.
- [Scale type](https://help.solidworks.com/2026/English/api/swconst/SolidWorks.Interop.swconst~SolidWorks.Interop.swconst.swScaleType_e.html): origin is 1.
- [ScaleUniform](https://help.solidworks.com/2023/english/api/sldworksapi/SOLIDWORKS.Interop.sldworks~SOLIDWORKS.Interop.sldworks.IScaleFeatureData~ScaleUniform.html): active uniform-factor property.
- [Bodies](https://help.solidworks.com/2011/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IScaleFeatureData~Bodies.html): scaled-body array under selection access.

See the [uniform-factor gotcha](../../../Gotchas/Research/Workers/SolidWorks/Transforms/UniformScaleProperty.md).
