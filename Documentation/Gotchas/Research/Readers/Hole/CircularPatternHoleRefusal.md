# A circular pattern can trigger the hole history check

The [original ACT batch](../../../../../re/Fusion/ActExtent/Evidence/Verification.json) records an extrusion history refusal for both circular pattern archives.
Replaying the same archives with the offset and hole reader changes that diagnostic.

At `99e75b47fba13e2c78fbb1dc74d95cd4572726c0`, both [source histories](../../../../../re/CadCampaign20261204/FusionNative/CircularScaleVerification.json) contained a sketch, extrusion, hole and circular pattern, in that order.
The [reader](../../../../../src/convert/adapters/Fusion/Native/Projection/ProjectVendor.py) selects the hole check because the graph contains `DcHoleFeature`.
The [history check](../../../../../src/convert/Formats/Fusion/Holes/SelectHole.py) requires exactly three features.
The fourth feature causes `Hole intent requires exactly sketch extrusion hole history` on both the baseline and count edit.

Use the [strict replay](../../../../Tasks/Research/CompareFusionAct.md#check-provenance-and-strict-decoding) to compare each source, outcome and diagnostic.
Keep both refusals and the original evidence.
All 37 outcomes and all 16 decoded documents matched the initial run.
Only these two refusal messages changed.
The [receipt fingerprint](../../../../../re/automation/FusionReader.py) includes the SDK revision and source digest, so compare document bytes separately.
