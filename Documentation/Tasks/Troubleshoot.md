# Diagnose a failed conversion

## Purpose

Identify the failure boundary before you change an input or option.
Use this procedure for public API calls, CLI failures, and output checks.

## Before you start

Keep the original source file.
Record the Kit source revision, Python version, operating system, and format identifiers.
Keep the exception type and complete error message in a private record.
Do not include private CAD data or credentials in a public report.

## Procedure

1. Identify the failing operation: selection, reading, validation, writing, or acceptance.
2. Find the matching symptom below.
3. Record structured error fields when available.
4. Apply the stated recovery action.
5. Repeat the operation only after its prerequisite changes.

Expected result: the report identifies the failure boundary and the evidence needed for repair.
Repeated execution of an unchanged unsupported input does not supply new acceptance evidence.

## Check format selection

Run `kit formats` to find the registered identifiers and aliases.
Replace `FORMAT` with the exact identifier or alias in `kit formats FORMAT --json`.

- **Missing or ambiguous reader.** Check `read`. Choose a matching reader with `--from FORMAT` or the SDK argument `source_format`.
- **Missing or ambiguous writer.** Check `write`. Use `write_extensions` when present. Otherwise, check `extensions`.
  Choose a matching suffix and use `--to FORMAT` or `destination_format`.

Stop if the required direction is unavailable. Renaming the source cannot change its contents.
Check [format limits](SelectFormat.md) before substituting a different file.

## Keep existing files

For `FileExistsError`, keep the source and the occupied file.
For conversion, choose a new destination. For inspection, specify a new report path with `-o FILE`.
Follow the [sample retry](FirstConversion.md#recover-without-replacing-a-file) to practice without using a private model.

If the JSON input does not describe a `CadDocument`, check which command created it.
A `kit decode` report is for inspection. Use the original source or a model saved by `kit convert`.

## Other symptoms

- **Missing Python module.** Import from `convert` in the [SDK environment](Install.md#package-identity). The isolated CLI tool has its own environment.
- **Invalid archive, XML or manifest.** Obtain an intact supported source.
- **`CapabilityLossError`.** Record the lost capabilities and the target format.
- **`ApplicationUsabilityError`.** Inspect `issues` and carrier reasons using the procedure below.
- **Short destination write.** Replace the failed stream before retrying.
- **Empty B-rep extraction.** Check the source content and read filters.
- **Vendor opens an empty model.** Record the body count and reject the acceptance claim.
- **Vendor control fails.** Discard the affected batch results.

## Read a CLI failure

- Exit status `1` indicates an operational failure. Handled errors produce JSON on standard error. A broken output pipe can return `1` without a diagnostic.
- Exit status `2` indicates invalid usage. Read the usage message and the command's `--help` output.
- An interrupt returns `130`.

For this example, supply a real `bracket.SLDPRT` file.
Choose unused paths for `bracket.FCStd` and `conversion-error.json`.
The shell can replace the error file before Kit checks the destination.
Run `kit convert bracket.SLDPRT bracket.FCStd --json 2> conversion-error.json`.

For a structured error, inspect `error`, `message` and any `details`.
Keep the source unchanged. Record the installed version with `kit --version`.
Do not retry with weaker policy settings to hide missing semantics.

## Read a usability error

This Python example requires a real `bracket.SLDPRT` source and an unused destination.
The requested conversion can fail before the writer checks usability.

```python
from convert import (
    ApplicationUsabilityError,
    convert,
)

try:
    convert(
        "bracket.SLDPRT",
        "bracket.FCStd",
        allow_carrier=False,
    )
except (
    ApplicationUsabilityError,
) as Issue:
    print(Issue.to_dict())
```

The handler prints the policy refusal. The conversion remains unsuccessful.

- `code` identifies `output_not_application_usable`.
- `format_id` identifies the rejected writer format.
- `issues` lists policy failures.
- `carrier_reasons` gives the reason for each affected capability.
- `unimplemented_capabilities` identifies missing writer support.
- `source_opaque_capabilities` identifies undecoded source information.

## Recovery boundaries

Do not disable archive limits to make malformed input pass.
Do not substitute a vendor application in the production conversion path.
Do not classify carrier output as editable native output.
Preserve partial extraction or stream results as failed-attempt evidence until cleanup is authorized.

For an ordinary documentation defect, use [the feedback procedure](../Maintenance/Feedback.md).
For a vulnerability, use [the private security procedure](../../.github/SECURITY.md).

## Sources

- [CLI exit codes](../../src/convert/Commands/MainEntry.py)
- [Usability error](../../src/convert/adapters/base/UsabilityError.py)
- [Registry errors](../../src/convert/adapters/registry/RegistryErrors.py)
- [Output policy](../../src/convert/adapters/base/WritePolicy.py)
