# Evaluate a conversion result

## Purpose

Determine what the writer reported and what still needs independent verification.
Use this procedure after a CLI conversion or an SDK write.

## Before you start

- Keep the terminal report or the returned Python result.
- Record the source file and source revision.
- Identify the information that the task must preserve.
- Identify the target application and version.

## Read a terminal report

Use `kit convert SOURCE DESTINATION --json` with a supported source and an unused destination.
The terminal shows the report. The destination contains the model.
For a worked example, [convert a sample part](FirstConversion.md).

1. Confirm `source_format` and `destination_format`. Both fields appear at the top level.
2. Compare `path` and `bytes_written` with the destination file.
3. Check `diagnostics` for messages about the write.
4. Read `application_usable` and `vendor_loadable` separately. Both are writer claims.
5. Check `dropped`, `requirements` and each transfer as described below.
6. Read `acceptance`. Identify any exact measurement that the writer matched.

The CLI report has no `output` or `document` field.
A neutral `kit decode` report holds the inspected model under `document`.
Keep the saved model for conversion. Do not pass an inspection report to `kit convert`.

## Read a Python result

For `convert`, record `source_format` and `destination_format` from the returned `ConversionResult`.
Its `document` is the neutral model used for writing. Its `output` is the `WriteResult`.
For `write_document`, use the returned `WriteResult` directly and record the source separately.

1. Read `adapter` to identify the writer.
2. For a file, check `path` and `bytes_written`.
3. Read `application_usable` and `vendor_loadable` separately.
4. Inspect `diagnostics` and `metadata`, including any compatibility mode.
5. Check `dropped`, `requirements` and each transfer.

## Result fields

- `application_usable` describes the writer's claim about using the output. Verify editing and rebuilding independently.
- `vendor_loadable` describes the writer's claim about opening the file. Verify that claim in the target application.
- `dropped` lists reported losses. Any loss fails lossless acceptance.
- `requirements` lists external requirements. Unmet requirements prevent acceptance.
- `transfers` records the representation of each reported capability. Check the mode and any carrier reason.
- The Python predicates `roundtrip_safe` and `near_lossless` summarize writer data. Neither establishes native editability or changes the acceptance criteria.

## Transfer modes and reasons

For each `capability`, read `mode`.

- `native` uses native target structures. Verify the required target behavior.
- `mixed` uses multiple representations. Check which information needs a carrier.
- `carrier` uses a preservation representation. Do not claim native editability.

If a transfer includes a carrier, inspect `carrier_reason`.

- `target_unsupported` identifies a target limitation.
- `writer_unimplemented` identifies a missing translation.
- `source_opaque` identifies a decoding gap.

`allow_carrier=False` does not reject every transfer with a carrier component.
The registry distinguishes target limitations from implementation and source-decoding gaps.
It also checks usability flags, external requirements, and dropped capabilities.
Read the complete [write policy](../../src/convert/adapters/base/WritePolicy.py) before designing a stricter application policy.

## Independent acceptance

The repository acceptance rule requires all relevant information to survive.
Vendor loadability alone is insufficient.
Carrier-only output and a non-editable replacement for source history fail the acceptance gate.
Task options cannot waive that gate.
The evidence must include these observations:

- Body count, volume, and center of mass.
- Units and tolerances for the comparison.
- The feature tree and its correspondence with the source.
- A change to a driving dimension.
- A successful rebuild with the expected geometry change.
- Assembly structure and constraints when applicable.
- Healthy control documents before and after the oracle batch.

Keep oracle execution in the isolated remote validation workflow.
See [oracle evidence](../Reference/Research/Oracles.md).

## If the task fails

If a required observation is missing, report acceptance as unverified.
If a required observation fails, report the measured failure.
Do not distribute incomplete output as a completed translation.
Do not substitute byte identity, a mode label, or a passing static check.

## Sources

- [CLI report fields](../../src/convert/Commands/WriteReport.py)
- [CLI format identifiers](../../src/convert/Commands/ConvertFile.py)
- [Conversion result](../../src/convert/engine/EngineResult.py)
- [Writer result](../../src/convert/adapters/base/WriteResult.py)
- [Transfer contract](../../src/convert/adapters/base/TransferContract.py)

For bounded SOLIDWORKS extrusion inspection, the reader consumes its existing
primary bound length consistently. XML order can otherwise confuse depth with a
start offset, wall thickness or second direction. This scalar repair does not
qualify those complete feature semantics; see the
[measured scope and limits](../Changes/Solidworks/Inspection/Model/SolidworksPrimaryExtrusionDimension.md).
