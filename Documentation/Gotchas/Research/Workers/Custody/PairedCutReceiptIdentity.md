# Identical P04 archives can have different readback receipts

## Expectation

Finding the eleven original SOLIDWORKS saves and a successful P04 readback can suggest that the receipt digest from the first published comparison is sufficient.

## Observed behavior

The [earlier collector](../../../../Changes/Research/Readers/Comparison/HistoricalCutBodyEvidence.md) and the [later controller run](../../../../Changes/Research/Workers/SolidWorks/FinalControlVisibility.md#original-order-queued-confirmation) observed the same archive roster.
The later run has its own collector commit, plan, measurements and receipt. Its independently reproduced comparison also has a different digest.
The [preflight](../../../../Changes/Research/Controller/Admission/PairedSourceReplay.md) rejected both substitutions even though the archive bytes agreed.

## Workaround

Start with the exact controller receipt and verify the referenced result. Verify the four accepted artifacts by length and digest before copying the three readback files to the private replay directory.
The controller prefixes their filenames with `readback.`. The cut verifier expects `receipt.json`, `plan.json` and `measurements.json`.
Preserve the files byte for byte, including their original line endings, and pin the source revision from that run's plan.
