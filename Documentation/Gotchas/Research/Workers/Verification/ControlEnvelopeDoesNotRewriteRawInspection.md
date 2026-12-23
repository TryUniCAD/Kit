# A control envelope does not rewrite a raw inspection

The ACT area inspector measured all five bodies with high calculation accuracy and collected both healthy-control samples, then failed its report because top-level `pins.control` was missing. The raw report status is failed and its original exception must remain preserved.

Both actual control samples identify the exact control input already predeclared in the original complete capture. A separate deep copy can add that exact pin and run the unchanged canonical `VerifyControls` verifier. Removing the added key must reconstruct the original report object exactly, including its failed status and errors. The source verifier hash, added field, native report hashes and result belong in a new receipt.

This supports independently checked measurements without claiming the raw report succeeded. It does not justify inventing a pin, changing samples, suppressing a failure, skipping an assertion or qualifying any CAD output. The earlier assessment that lacked area data also remains failed; the later inspection must supply independent actual area values for the same immutable exports.

[The ACT admission stage](../../../../../re/CadCampaign20261204/FusionActTail/Admission/README.md) records exact canonical source, deep-copy checks, area/pose comparisons and source/data preservation. ACT tail grammar and strict Move editing remain unqualified.
