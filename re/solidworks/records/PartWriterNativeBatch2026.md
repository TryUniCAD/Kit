# Native batch for the part writer

The [request file](../measurements/2026/PartWriterRequests.json) lists 47 generated files that SOLIDWORKS has not measured.
[`RunPartRequests.py`](../../tooling/sw2026/RunPartRequests.py) prepares and measures them. **It has not been run with SOLIDWORKS.**

## Before the run

1. Pause the `authoring-solidworks` pool of each live supervisor. Wait until its running jobs end.
2. Close SOLIDWORKS. No `SLDWORKS` process may run.
3. Do not start a capture, a gate or another verification before the batch ends.
4. Use a clean checkout and Python 3.13.0 with `pywin32`. Keep the output on a local solid-state disk.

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

`Result.json` binds each result to the SHA-256 of the file. The raw responses are next to it.
If a control fails or SOLIDWORKS becomes busy, `batch_valid` is `false`. Discard that batch.
A failed file does not stop the batch. A session that does not answer in 450 seconds does.
Then look for an open SOLIDWORKS dialog, and close that process before you resume the capture pool.

A passed batch does not release a file by itself. The writer needs a reviewed receipt for the exact files.

## Checks so far

- Both prepare commands made all 47 files with the requested hashes.
- With the first 33 files, the run was simulated with replaced measurements. A correct batch passed. A wrong volume, a failed control and a busy SOLIDWORKS were reported.

The four reserved line bosses in the earlier preparation are not in this batch.
