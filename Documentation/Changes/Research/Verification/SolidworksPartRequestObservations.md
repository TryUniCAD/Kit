# Native observation attempts for 47 SOLIDWORKS writer outputs

The [observation index](../../../../re/solidworks/measurements/2026/PartWriterNative47/Observations.json)
records **47 generated hashes, zero measured files and zero accepted files**.
It preserves the failed controls for [A12-PartWriterNative47](../../../Reference/Research/AutomationSteps.md#a12-partwriternative47).
The writer, measurement rules and publication gates are unchanged.

## Preparation

The [request manifest](https://github.com/TryUniCAD/Kit/blob/a681d4a51f74c8e8803c706f35565389f0a25be6/re/solidworks/measurements/2026/PartWriterRequests.json)
and [worker](https://github.com/TryUniCAD/Kit/blob/a681d4a51f74c8e8803c706f35565389f0a25be6/re/tooling/sw2026/RunPartRequests.py)
come from `a681d4a51f74c8e8803c706f35565389f0a25be6`.
The 30 design requests contain 47 distinct file entries. Windows Python
3.13.0 generated [19 zlib files](../../../../re/solidworks/measurements/2026/PartWriterNative47/Classic/Packet.json)
and 3.14.6 generated [28 zlib-ng files](../../../../re/solidworks/measurements/2026/PartWriterNative47/Modern/Packet.json).
Matching the complete multiset of request ID, compressor and SHA-256 against
`generated_files` produced no missing, duplicate or additional rows.
Packet expectations are design inputs. They contain no measurements.

Packet files here use UTF-8 and LF. Replace each LF with CRLF without any
other change to recover the exact Windows packet digests in the controller
receipts. The index records both representations. Both installations used
the same registered SOLIDWORKS executable, version 34.5.2.0604.

## Observations on January 1, 2027

Each operator job selected `--only circle-gamma` under its own capacity-one
application lease. The eight planned sessions included both compressor
variants, saved edits and bracketing controls.

| Attempt | Startup dialog observed by operator | Controller outcome |
| --- | --- | --- |
| [Group 01](../../../../re/solidworks/measurements/2026/PartWriterNative47/Group01/Result.json) | Server unreachable on the second desktop | [waiting_application](../../../../re/solidworks/measurements/2026/PartWriterNative47/Group01/Receipt.json) |
| [Group 02](../../../../re/solidworks/measurements/2026/PartWriterNative47/Group02/Result.json) | Inconsistent license key on the primary desktop | [waiting_application](../../../../re/solidworks/measurements/2026/PartWriterNative47/Group02/Receipt.json) |

Both workers reported COM server startup failure on the first P03 control.
Neither reached a document open. Both batches are invalid. The dialog codes
are separate operator observations. Each directory preserves the raw worker
response as `ControlBefore.json`, the raw batch report as `Result.json` and
the equivalent compact JSON as `ControllerResult.json`. The controller
receipt binds the compact bytes. No application lease remains held.

## Resume

Keep the recorded worker and both failed controls as historical evidence.
For the next licensed batch follow [capture recovery](../../../Tasks/SolidWorksCaptureRecovery.md#application-startup)
and the [version 2 procedure](https://github.com/TryUniCAD/Kit/blob/3c8349c903987a9661df5bd717ccc87553ce9725/re/solidworks/records/PartWriterNativeBatch2026.md)
from [PR #985](https://github.com/TryUniCAD/Kit/pull/985).
This preparation uses worker SHA-256 `fd7b326e23e49915b16613f053b941802d8e88f5d9c2a8f680ec3bf3b1b44875`.
The [grouped Windows preparation](https://github.com/TryUniCAD/Kit/blob/274dad29f9782e924442c0ebd55a40b03f90ff93/Documentation/Changes/Research/Automation/SolidworksPartSessionEvidence.md#grouped-preparation-on-2027-01-02)
reproduced both packet digests at `3c8349c903987a9661df5bd717ccc87553ce9725`.

Use a licensed idle desktop, a fresh job, the current worker and packet
bindings, and an unused output directory. Verify the input list, sizes,
hashes and session plan before starting the application. Start with
`--only circle-gamma` and require both files and eight planned sessions.
There are 151 sessions across five groups with healthy controls before
and after each group. Preserve the complete private `NativeInputs` tree,
including saved edits and failed observations. Verify process exit,
measurements, restoration and the independent reopening of each saved
edit. Review the exact evidence for each file before qualification.
No session has run with this preparation.

## Delivery

[PR #980](https://github.com/TryUniCAD/Kit/pull/980) at `3c76ded02aafd6880123aba78d255e7fb8d572f7` delivered this record.
The [accepted queue candidate](https://github.com/TryUniCAD/Kit/actions/runs/53231307403) landed as [`30689962a87e804d6711ce49355c6bb71d547fde`](https://github.com/TryUniCAD/Kit/commit/30689962a87e804d6711ce49355c6bb71d547fde).
The main and tested tree is `929cf6c580d9f67d47f0a5e98b4445ba9ade95ef`. No native measurement followed from this delivery. All 47 observations still require a valid license and healthy controls.
