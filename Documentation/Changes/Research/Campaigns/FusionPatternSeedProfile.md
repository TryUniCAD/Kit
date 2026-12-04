# Select the authored circular pattern seed

The selected rectangular-pattern recipe now selects the unique profile bounded by one sketch circle. Face-supported sketches can include inherited profiles, so selecting index zero extruded the surrounding face region and failed native pattern creation.

The builder rejects missing or ambiguous circular profiles. Independent analytic geometry and native definition verification remain required. This affects the research capture recipe only.

A subsequent exact definition readback found the unspecified secondary quantity was three. The builder now explicitly sets the secondary direction to one instance, with 15 mm spacing and no symmetry. The independent single-direction quantity check remains one. This explicit initialization requires a new native capture; the earlier failed check is preserved. API contract: [setDirectionTwo](https://help.autodesk.com/cloudhelp/ENU/Fusion-360-API/files/fusion_RectangularPatternFeatureInput_setDirectionTwo.htm).

Verification: actual native direction and seed-mass diagnostics establish the failed assumption at source `57e6d88b`; syntax compilation passed for the correction. Corrected native capture remains pending. See [the profile-order gotcha](../../../Gotchas/Research/Workers/Verification/FusionFaceSketchProfileOrder.md).

The corrected circular seed measured 8,141.371669411548 cubic millimetres. Identical compute still failed. An explicit Adjust compute diagnostic produced 8,282.743338823095 cubic millimetres and the independently expected center of mass. The linear recipe now requests Adjust and verifies its exact native enum value 2; circular patterns retain Identical value 1. This diagnostic is not qualification: its canonical report rejected the deliberately changed compute setting, and the owned API process failed to exit. Recovery and a new canonical capture remain required. Evidence: job `18bdeb660d79cce18d899457e9b29cff`, probe SHA-256 `2d8e7dfd3715dfe277a77ae9bb294cf98354c8169e09f32608df0d1978a75051`.

Subsequent canonical phases A and B passed at `44b4e49cb2286c83aca7c4df26aea728eaa3df74` for linear pattern and move. Both independent geometry/definition checks and healthy controls passed. A separate process reopened the files, edited count from two to three and translation from 10 to 15 mm, reopened the saved edits, and restored the baseline values. Both processes exited cleanly. `re/CadCampaign20261204/FusionNative/PatternMoveVerification.json` binds the reports and four retained archives. Complete strict decoding and same-family holdouts remain unfinished.
