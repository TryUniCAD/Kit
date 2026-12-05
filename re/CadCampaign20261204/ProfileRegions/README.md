# Face-supported profile region investigation

The three discovery up-to cases remain withheld. No acceptance rule changes here.

The preserved diameter-10 mm, target-plane-39 mm case was authored and reopened with source `c002199a9bd492c77eb3392940468f92bf7cc7a4` on SOLIDWORKS `34.4.1`. Its `RecipeProfile` contains one nonconstruction circle. The native sketch reports two regions. The measured section area agrees with that circle. These facts persist across 17 measurement readings, including original/reopen/rebuild, driving edits, restoration, units and principal-frame variants. `MeasuredProfileStates.json` retains their exact observation paths.

The scalar observations do not identify the second region. A surrounding region inherited from the support face is a candidate, not an established mechanism. Do not copy the Fusion face-profile finding into a SOLIDWORKS claim. Construction geometry can also partition regions in the documented API, so neither the number of authored nonconstruction segments nor whole-sketch section area proves a selected region roster.

## Reproduce the preserved-evidence inspection

Run in the task checkout with Python 3.14 and an unused output path:

```sh
.venv/bin/python re/CadCampaign20261204/ProfileRegions/InspectMeasurements.py \
  --measurements /private/tmp/KitSwResume20261204/UpToRejectedMeasurements.json \
  --output /private/tmp/KitUpToProfileStateInspection.json
```

The command refuses a changed native measurement hash. It extracts the existing vendor measurements; it does not simulate an oracle or modify capture admission. An exit of zero means the evidence extraction completed. It does not mean the feature passed.

## Collector instrumentation

`Programs/ProfileRegionRead.cs` enumerates regions, contours, loop classifications, edge curves and trim parameters, vertices, and the supporting face boundaries. `ProgramMeasure` adds the resulting `profile_topology` field to closed-sketch readings in the written-recipe report. The shared `SolidWorksCapture.cs` collector is unchanged, so entry points that do not compile `Programs/**/*.cs` acquire no new helper dependency. The reported curve and vertex coordinates retain their API metre convention and each sketch's model-to-sketch transform. Their coordinate interpretation must be qualified from the next native measurements; they are not labelled as proven world coordinates.

The up-to branch in `ProgramMeasure.ExtrudeReading` adds `selected_profile_topology` while it already holds selection access for the end-plane reference. The existing `finally` releases that access. The instrumentation does not select, edit, rebuild or save any geometry itself. It preserves empty selected-contour arrays as a measured result; an empty selection does not prove which region the feature used. API errors and count disagreements fail the measurement rather than producing a success fallback.

The new source is included automatically by `Programs/**/*.cs` compilation and `SolidSourceSet`'s recursive source inventory. A new source revision and regenerated receipts are required; old queued jobs and their evidence must not be relabelled.

## Next native evidence

1. Compile the exact sealed source against the installed interop on the actual PC without launching SOLIDWORKS.
2. In an exclusively owned, fresh native session, reproduce the up-to case and a separate plane-supported circle control between healthy controls.
3. Inspect the complete region/loop/edge roster in baseline and fresh reopen, distinguishing the authored circle from every other boundary and qualifying the API coordinate frame.
4. Inspect the selected feature contours under selection access. If the selection is empty or ambiguous, retain that gap and add an explicit selected-region authoring contrast before changing verification.
5. Freeze a geometry-bound rule and test independent face dimensions, circle radii, principal frames and same-family holdouts before promoting it.
6. Rerun every original capture/verification gate for all three withheld cases. Keep failed attempts, historical budgets and old source receipts unchanged.

## Primary API references

- [Sketch regions](https://help.solidworks.com/2025/English/api/sldworksapi/SOLIDWORKS.Interop.sldworks~SOLIDWORKS.Interop.sldworks.ISketch~GetSketchRegions.html) returns a region array; it supplies no one-region invariant.
- [Region semantics](https://help.solidworks.com/2024/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISketchRegion.html) describes bounded sketch areas and notes that a centerline can partition them.
- [Official region traversal example](https://help.solidworks.com/2023/English/api/sldworksapi/Get_Sketch_Regions_Example_CSharp.htm) traverses each region's loops, edges and vertices.
- [Extrusion contours](https://help.solidworks.com/2023/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IExtrudeFeatureData2~Contours.html) can contain both sketch contours and sketch regions and requires the documented selection-access lifecycle.
- [Edge parameterization](https://help.solidworks.com/2012/english/api/sldworksapi/solidworks.interop.sldworks~solidworks.interop.sldworks.iedge~getcurveparams3.html) requires fetching the underlying curve before its parameter data.
- [Circle parameters](https://help.solidworks.com/2021/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ICurve~CircleParams.html) records the centre, axis and radius; the trim parameter range distinguishes a circle from an arc.

The source handoff manifest records exact instrumentation hashes. Native compilation and execution remain unverified until the root supplies their revision-bound receipts.
