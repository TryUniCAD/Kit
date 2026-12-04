# SOLIDWORKS profile topology evidence

Research sketch measurements now record region and contour boundaries, loop classifications, edge curve parameters and trim ranges, vertices, and support-face boundary geometry. Up-to extrusion measurements also record selected contours during the existing selection-access lifecycle. These fields expose the geometry needed to investigate the three withheld face-supported circle cases.

The collector does not alter geometry, select a region, or change admission criteria. Existing `CheckProfile` region assertions remain unchanged. API errors and inconsistent censuses fail the measurement. Coordinate values retain their documented API metre convention and model-to-sketch transform until native qualification establishes their interpretation. Empty selected-contour arrays remain explicit evidence gaps.

Use the existing source-pinned SOLIDWORKS capture workflow after committing the added `Programs/ProfileRegionRead.cs` and regenerating source receipts. Recursive native source inventories and `Programs/**/*.cs` compilation include the new helper. Compile on the actual PC before capture and retain the original failed attempts.

[The investigation procedure](../../../../re/CadCampaign20261204/ProfileRegions/README.md) describes the native contrasts and same-family holdouts required before any geometry-bound verifier repair. [The gotcha](../../../Gotchas/Research/Workers/SolidWorks/Profiles/FaceSupportedSketchRegionCount.md) explains the observed two-region scalar mismatch.

Verification so far: the sealed original native measurement was independently inspected across 17 readings, each with a two-region face-supported circle and matching circle section area. Source diff whitespace checks passed. Native compilation and execution of this added instrumentation are pending; no case is newly admitted, no feature is qualified, and no completion claim follows from these diagnostic fields.
