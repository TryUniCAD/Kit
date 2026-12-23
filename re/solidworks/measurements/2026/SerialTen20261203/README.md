# Serial SOLIDWORKS campaign

Failed qualification: all ten complete runs retain native-saved readback failures.

All 20 generated candidates passed the existing native comparison and their saved-edit reopen checks.
The 20 independently native-built controls passed native measurements but failed semantic readback after editing and saving.
All ten before/after control pairs were healthy.

## Evidence identity

Tested composite revision: `1940c5dbc6ca110be8a48e783889ff5ecdf0d4a5`.

The immutable runtime is available on `codex/solidworks-ten-runtime-20261203`.
It combines the requested main revision and PRs #461 and #459.
PR #459 merged into main during execution; the campaign remained pinned.
The public SDK source tree matches checked main `3148537f5ee87f0a9e867386b6090f41a911e7a9`.

Source: `re/solidworks/measurements/2026/AutomationSemantics/Acceptance703/Writer/reconstruction.SLDPRT`.
Source SHA-256: `483d819c9b42b8d261a3510745f28a7a2bda3bda90230061df4200996372b773`.
The writer input is a Kit-generated cold part.
Native-built controls remain in separate Author directories.
No proprietary software, part template, SDK assembly or decompiled listing is included.

## Final execution

One resident reader handled 10 requests with one initialization, PID 41880, and exit status 0.
The campaign process returned 1 because qualification failed.
Forty native model cases completed forty driving-edit, save and fresh-process reopen cycles.
Source inventories remained unchanged throughout all ten batches.
Event timestamps prove each run finished before its successor started.

| Run | Edited depth (mm) | Generated candidates | Vendor-saved control readbacks | Measured edited volume (mm³) |
| --- | ---: | --- | --- | ---: |
| 01 | 2.37 | 2/2 passed | 2/2 failed | 1782.240000 |
| 02 | 3.83 | 2/2 passed | 2/2 failed | 2880.160000 |
| 03 | 5.29 | 2/2 passed | 2/2 failed | 3978.080000 |
| 04 | 7.61 | 2/2 passed | 2/2 failed | 5722.720000 |
| 05 | 11.47 | 2/2 passed | 2/2 failed | 8625.440000 |
| 06 | 13.93 | 2/2 passed | 2/2 failed | 10475.360000 |
| 07 | 17.89 | 2/2 passed | 2/2 failed | 13453.280000 |
| 08 | 23.41 | 2/2 passed | 2/2 failed | 17604.320000 |
| 09 | 31.67 | 2/2 passed | 2/2 failed | 23815.840000 |
| 10 | 43.19 | 2/2 passed | 2/2 failed | 32478.880000 |

Each model measured one solid with 9 faces, 21 edges and 14 vertices.
The unchanged 9.73 mm original measured 7316.96 mm³.
Per-run independent checks retain expected and measured centers of mass and topology.

## Reader failure

SOLIDWORKS completed all control edits, saves and reopens without a native measurement failure.
Kit lost the exact depth, closing sketch line and saved-body projection on the edited vendor-built files.
For the first control, native depth was 10.703 mm while the public reader reported 10.7 mm.
Tracing all 20 failed controls found `KeyError: BODY_MATCH` during saved body association.
Each had `cmgr_f658 = 1` and extra resolved metadata.
The current missing-attribute exception only covers `cmgr_f658 = 0` without extra metadata.
The fallback returned the earlier incomplete model.
The source remains valid in SOLIDWORKS.

Existing deterministic file-scope inference recovered the exact scalar at byte offset 10456.
It emitted a research-only raw scalar reader, not a verified public-reader repair.
The public reader pass reports `no_verified_patch`.
The raw inferred pattern is not promoted into production.

## Archives and replay

Each Run archive contains 82 files with exact per-file hashes in its accompanying Manifest JSON.
These include native-built controls, writer candidates, neutral inputs, receipts, measurements, saved edited inputs and complete failed checks.
EarlierNativeAttempt retains the initial failed native attempt, before edited-input retention was added.
PreparationFailure retains the campaign preparation error and its repair rationale.
SavedEditInference retains deterministic diagnosis of a retained failed edit.
RestrictedInferenceFailure retains the denied atomic-publication attempt before the native-context retry.
ArchiveIndex.json binds the transport files and the uncompressed manifests.

Use the tested runtime from a new checkout with Python 3.14 and the locked Windows dependencies.
The machine must have licensed registered SOLIDWORKS and its standard English part template.
Run the archived script from that checkout:

```powershell
python -B re/solidworks/measurements/2026/SerialTen20261203/Run.py
```

The script refuses an existing output directory.
It creates `.rescratch/SerialTenAttempt03` and preserves all failed comparisons.
Native application access remains exclusive through the existing mutex.

## Project automation check

The existing agent workflow requires project selection, explicit claims and evidence-backed status updates.
Existing planning helpers successfully read the live project through GraphQL and REST.
The importer uses generated repository planning records and preserves an existing In Progress state.
A separate scoped update used those same helpers to fill only this campaign’s missing metadata.
ProjectHelperReadback.json records the read-only check.
ProjectTaskSync.json records the separate metadata write and verified readback.

No checked-in unattended loop selects a GitHub project scope, executes its decoder and marks it Done from qualified results.
The current campaign uses one fixed supported model and ten depth variations.
It does not demonstrate project-driven work selection.

## Qualification limits

All ten complete-run verdicts remain failed.
Generic writer receipt attachments retain pending qualification and false publication flags.
Portable completeness, wider source-to-target preservation, exact SDK publication and merge-group acceptance remain unestablished.
Successful cold-part measurements do not close the native-saved reader failure or any broader project scope.

See [the change entry](../../../../../Documentation/Changes/Research/Automation/SolidWorksSerialTen.md).
