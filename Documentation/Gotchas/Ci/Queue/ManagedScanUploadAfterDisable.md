# In-flight managed scans cannot upload after service disablement

Expected: disabling managed Code Quality after replacement checks pass allows an already-running analysis to finish uploading.

Actual: [PR466 job 145728257257](https://github.com/TryUniCAD/Kit/actions/runs/47537547697/job/145728257257) completed analysis but failed publication because Code Quality was no longer enabled. The action reported a configuration error. Disabling the service did not retroactively remove or neutralize that historical check.

For future rollouts, let in-flight managed scans finish before disabling the service. When the replacement is already active, retain the old result and run fresh current-head CI under the replacement. Do not fabricate a successful check, re-enable duplicate scanning as a workaround, or bypass merge-queue acceptance. The replacement and its exact successful revision are recorded in [the activation entry](../../../../Changes/Ci/DecodingPrCodeql.md).
