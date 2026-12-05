# Offset-plane inverse transforms use source metres

An offset plane's saved transform is not its world origin. In the positive discovery A/E/B controls, the live source distance and source root are +0.015, +0.018 and +0.015 metres. The saved inverse world-to-plane translation is negative. The neutral and independently measured world origins are +15, +18 and +15 millimetres.

Derive the source world frame from the actual parent and owned control. Use the existing `FrameXform` operation to calculate the complete inverse placement in metres, then compare its full structure and values with the saved transform. Convert to neutral millimetres once. Copying an inverse translation into a world origin reverses the construction; applying the unit conversion twice changes its scale.

Preserve the raw construction flags. Numeric agreement of two translations does not establish a reversal flag's physical meaning. The initial bound reader accepts the measured positive branch and explicitly refuses other domains.

The deterministic scalar/frame reconciliation is recorded in `re/CadCampaign20261204/SolidWorksOffsetPlaneSemantics/BoundIntent/FrameEvidence.json`. It compares all three original roots, normals, complete inverse placements and twelve neutral/native frame coordinates. This is source-intent evidence; it does not establish target native acceptance or held-out generalization.
