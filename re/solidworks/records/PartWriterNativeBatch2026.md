# Native batch for the part writer

The [request file](../measurements/2026/PartWriterRequests.json) lists 47 generated files that SOLIDWORKS has not measured.
[`RunPartRequests.py`](../../tooling/sw2026/RunPartRequests.py) prepares and measures them. [Two startup attempts](https://github.com/TryUniCAD/Kit/pull/980) failed before the first control could be measured. No new candidate has passed.

## Before the run

1. Pause the `authoring-solidworks` pool of each live supervisor. Wait until its running jobs end.
2. Close SOLIDWORKS. No `SLDWORKS` process may run.
3. Do not start a capture, a gate or another verification before the batch ends.
4. Use a clean Git checkout and Python 3.13.0 with `pywin32`. Keep private output on a local solid-state disk outside the checkout.
5. Hold the exclusive A03 application lease for the entire desktop group, including controls and all reopens. Do not retry a failed startup until the application is available and prior operations have settled.

The tool stops at the start if SOLIDWORKS runs or if another tool holds the SOLIDWORKS lock.
The lock is free for a short time between two sessions, so step 1 is necessary.

## Commands

`python3.13` has zlib 1.3.1. `python3.14` has zlib-ng. Prepare each set with its own Python:

```sh
python3.13 -B re/tooling/sw2026/RunPartRequests.py prepare --packet C:/KitPartRequests/Packet
python3.14 -B re/tooling/sw2026/RunPartRequests.py prepare --packet C:/KitPartRequests/Packet
python3.13 -B re/tooling/sw2026/RunPartRequests.py plan --packet C:/KitPartRequests/Packet
```

These commands do not start SOLIDWORKS. This command starts it:

```sh
python3.13 -B re/tooling/sw2026/RunPartRequests.py run --packet C:/KitPartRequests/Packet --output C:/KitPartRequests/Result01
```

Add `--only <id>` to measure one request. Repeat it for more. Each run needs a new output folder.
Every selected ID requires all its requested compressors. For example, `plan --only circle-gamma` with the packet argument must report two files and eight sessions. Missing, duplicate or altered inputs require a new preparation. The runner reads the design back from the hash-checked bytes before starting any desktop.

## Sessions

The full batch needs **143 SOLIDWORKS sessions**, one after the other:

| Use | Sessions |
| --- | ---: |
| Healthy control before and after | 2 |
| Open, rebuild, edit and save each file | 47 |
| Open each saved edit in a fresh process | 94 |

An earlier circle batch needed about 34 seconds for each session. The full batch then needs about 80 minutes.

## What it measures

Each file goes through the [guarded measurement tool](../../automation/NativeAcceptance/SolidWorksMeasure.py):

- fresh open, full rebuild, feature tree, sketch entities, relations and driving sizes
- body count, volume, area, centre of mass and part density
- each driving size raised by 10 percent, one at a time, then rebuilt, measured, saved and restored
- each saved edit opened in a new process, rebuilt and measured

The expected sizes, density and volumes come from the design before the run. They are in `Packet.json`.
The tool has no expected area or centre of mass. It records them, and compares them between the edit and the reopened file.

## Result

`Result.json` version 2 binds each result to the SHA-256 of the file. The raw responses are next to it. `observations` lists the session directories, roles and source hashes. Validated responses also carry hashes of the request and response, the PID, the process creation time and the request nonce. The session count covers successful measurements. Use the observation list and raw inputs to investigate interrupted attempts.

Each `NativeInputs/<label>` directory retains the source part, request, response and any saved edits and save returns that were produced. Keep the entire private tree. A missing response leaves a partial session for owner recovery. Keep rejected observations separate from qualification evidence.
If a control fails or SOLIDWORKS becomes busy, `batch_valid` is `false`. Discard that batch.
A failed file does not stop the batch. A session that does not answer in 450 seconds does.
Then look for an open SOLIDWORKS dialog, and close that process before you resume the capture pool.

A passed batch does not release a file by itself. The writer needs a reviewed receipt for the exact files.

## Compare a saved edit offline

Use the candidate source hash from the request and the corresponding saved edit hash recorded before reopening. For example, in a group containing only the two circle-gamma variants, compare the first candidate and first edit using the following command after setting the two digest variables.

```powershell
python -B re/tooling/sw2026/RunPartRequests.py inspect-edit --candidate C:/KitPartRequests/Result01/NativeInputs/00-circle-gamma --index 0 --reopen C:/KitPartRequests/Result01/NativeInputs/00-circle-gamma-reopen-0 --source-sha256 $SourceHash --edit-sha256 $EditHash
```

This reads the request, response and part files without launching SOLIDWORKS. It checks the original and restored states, request identities, saved bytes and the fresh reopen against the measured edit. It returns a comparison and the raw record hashes. It cannot authenticate an unsigned archive, recreate missing older process observations or qualify the design, controls or batch.

For current records, use the process creation and exit ticks from the same owned Windows handle. Require a zero exit code, confirmed exit, a new nonce and a later process start than the preceding exit. Keep each control PID separate and use a distinct PID for the editor and its verifier. Retained edit and restore observations after a failed save are diagnostic only. A truncated response cannot qualify a session. The [saved edit evidence notes](../../../Documentation/Gotchas/Research/Workers/SolidWorks/Verification/PartSaveEvidence.md) describe the checks.

## Checks so far

- Both prepare commands made all 47 files with the requested hashes.
- With the first 33 files, the run was simulated with replaced measurements. A correct batch passed. A wrong volume, a failed control and a busy SOLIDWORKS were reported.

The four reserved line bosses in the earlier preparation are not in this batch.
