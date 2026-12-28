# Verify a second SOLIDWORKS edit through Kit JSON

The [measured interchange command](SolidworksMeasuredJson.md) can export a regenerated part again. To undo a depth edit, export the edited part with its own measurement, keep the metadata from that new export, change both D1 and the boss length back to their original values, then publish to the original measured locator with the original receipt. Use an unoccupied destination and keep the original file safe. Preserve the full floating point values.

The [compatibility cases](../../../../tests/Convert/Solidworks/PlainWriting/ColdPartEditTests.py) now exercise this sequence on Windows when the runtime reproduces the measured controls. The original source is already absent at first publication. A second CLI process exports the edited part. The check removes the edited file, verifies the new digest, locator, epoch and depth in JSON, then restores the original with another CLI process. Both publications must report exact offline measurement, no dropped capabilities and the expected byte count. Both files are compared byte for byte with their independently measured reconstructions. The final strict read checks D1.

## Read the evidence

Use the existing merge queue platform reports. In each Windows shard's `Report.jsonl`, find the call for `TestEditedJson[Baseline]` and `TestEditedJson[HeldOut]`. Require a passed call and the captured stdout JSON in `sections` for each case. The record includes the profile, compression runtime and `measured_part_edit`.

| Value           | Evidence                                                                                                                                                                                                  |
| --------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `cli_restored`  | Both CLI publications succeeded and the restored bytes matched the original. Compare both SHA-256 values with the [independent envelopes](../../../../re/solidworks/measurements/2026/EncoderRoundTrip/). |
| `stream_edited` | The measured edit succeeded through the SDK stream only.                                                                                                                                                  |
| `refused`       | The generated input missed its receipt digest and the CLI refused export without creating JSON. Both output digests are null.                                                                             |

Missing records leave the branch unverified. Keep the queue revision and both reports with the evidence. See [the reporting pitfall](../../../Gotchas/Ci/Testing/MeasuredEditBranchEvidence.md).

## Scope

[PR #940](https://github.com/TryUniCAD/Kit/pull/940) merged at [d8feb8edf3](https://github.com/TryUniCAD/Kit/commit/d8feb8edf3b923258895c010bc3280dd974adf25). The [Windows platform reports](https://github.com/TryUniCAD/Kit/actions/runs/52349673521) and [native file compatibility reports](https://github.com/TryUniCAD/Kit/actions/runs/52349673690) each recorded eight passing cases, including exact unchanged Skew and Step output after source removal. Those reports lack the two edit outcomes described above. The new reverse checks require their own queue evidence.

The checks reuse archived measurements for the existing line-loop profile. They do not run SOLIDWORKS, extend the production writer, qualify vendor-authored inputs or change the [catalogue](../../../Maintenance/ConversionBacklog.md#b10-measuredpartjson).

The [opening follow-up](https://github.com/TryUniCAD/Kit/commit/3e80bd50a3cf3cbc6422baf57ace8a94cf5c6e09) passed [collection](https://github.com/TryUniCAD/Kit/actions/runs/52353468290/job/161926863057), [conversion preflight](https://github.com/TryUniCAD/Kit/actions/runs/52353468290/job/161926863127) and [Python steering](https://github.com/TryUniCAD/Kit/actions/runs/52353468208/job/161926795647). These checks leave the Windows process outcomes pending [PR #941](https://github.com/TryUniCAD/Kit/pull/941) queue execution.
