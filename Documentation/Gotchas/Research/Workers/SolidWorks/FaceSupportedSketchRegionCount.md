# Face-supported circle sketches can report two regions

The catalogue verifier expected one sketch region for every closed authored profile. A fully defined circle on a block's top face instead reported two regions in the SOLIDWORKS `34.4.1` up-to discovery case. The circle radius was 5 mm, its centre was `(20, 10, 10)` mm, and the measured section area was `78.53981633974486` mm². The same two-region count persisted after unchanged rebuild. The other two up-to discovery cases failed the same guard.

The scalar collector did not record either region's boundaries or the extrusion's selected contours. A second region inherited from the support face remains an inference. The [region API](https://help.solidworks.com/2025/English/api/sldworksapi/SOLIDWORKS.Interop.sldworks~SOLIDWORKS.Interop.sldworks.ISketch~GetSketchRegions.html) returns an array and does not promise one region per closed profile. [Region documentation](https://help.solidworks.com/2024/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISketchRegion.html) also notes that a centreline can split sketch regions.

Keep these cases withheld. Record the complete region, contour and support-face boundary geometry, then match the selected feature profile to the authored circle before changing verification. Do not accept an arbitrary count, replace one with two, or infer native acceptance from a correct whole-sketch section area. Preserve every remaining geometry, feature, edit, reopen and control gate.

[Evidence and collector procedure](../../../../../re/CadCampaign20261204/ProfileRegions/README.md) records 17 preserved native readings, source hashes and the required qualification steps. Collector instrumentation is not yet a qualified verification rule.
