# Face-supported sketch regions include the support boundary

The written up-to-plane recipe authors one circle on a block face.
Its native region count is two, although the authored profile contains one closed circular contour.
The original verifier expected one region and rejected matching geometry and section area.

The retained SOLIDWORKS 2026 measurements report the same distinction before and after rebuild, edits, restoration and saved-file reopening.
The baseline circle area is 78.53981633974486 square millimetres.
Its 10.5 mm diameter edit measures 86.59014751456868 square millimetres.

Use the native contour roster to prove the authored loop separately from the region count.
The verifier requires one closed contour, its exact nonconstruction entity identity, correct face support, two regions and the independently calculated area.
It retains the existing geometry, parameter, body and lifecycle checks.

The vendor documents [sketch regions](https://help.solidworks.com/2023/english/api/sldworksapi/SOLIDWORKS.Interop.sldworks~SOLIDWORKS.Interop.sldworks.ISketch~GetSketchRegions.html) and [sketch contours](https://help.solidworks.com/2022/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISketch~GetSketchContours.html?format=P&value=) as separate inventories.
Fresh native verification at `681691cbeb88232819caaa7998301c188a0bfce1` accepted the corrected collector through baseline, rebuild, parameter edits, restoration, units and basis variants, and independent process reopening.
The complete native verifier rejected missing or extra contours, incorrect or construction entity ownership, and incorrect region count or area in six separately marked negative evidence copies.
See the [retained campaign](../../../../../re/automation/Acceptance/CatalogueResident20261203/README.md).
