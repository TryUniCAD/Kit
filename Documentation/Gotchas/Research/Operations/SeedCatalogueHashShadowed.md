# Capture reports can overwrite the catalogue hash

A seed entry must identify the exact CatalogueResult.json that the worker recorded.
The capture loop reused its hash variable for each job report.
The guard then rejected an untouched catalogue with `sealed bytes changed`.

Keep the catalogue digest separate from each capture report digest.
Validate the sealed files against disk and each report against its store object.
A mismatched existing entry still needs verification against the retained worker and job records.
Do not replace a failed digest with the current file hash.

The [deployment check](../../../../re/automation/Operations/CaptureGuard/Boundary/CheckBundleOps.py) reproduced the failure on synthetic data and passed after the repair.
