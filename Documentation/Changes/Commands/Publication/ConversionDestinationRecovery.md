# Recover from a refused conversion destination

When an output already exists, `kit convert` identifies the conflicting path and asks for an unused destination.
If the suffix is unknown or ambiguous, the message directs you to `kit formats` and `--to FORMAT`.
The same guidance applies to an unknown writer or a destination that the selected writer rejects.

## Retry

Keep the source and any existing output.
Run `kit formats` and check the writer identifier and output suffixes.
For a supported Fusion rectangle named `design.f3d`, choose an unused path such as `recovered.json`.

```sh
kit convert design.f3d recovered.json --to interchange.json --json
```

An explicit writer still checks the destination. The JSON writer requires a `.json` filename.
Stop if no registered writer supports the intended output.
See the [command-line guide](../../../Tasks/CommandLine.md#limits-and-recovery) and [writer suffix rules](../../../Gotchas/Conversion/Commands/WriterSuffixFallback.md).

## Diagnostics

These refusals return status `1` with empty standard output.
Standard error contains one JSON object with `error` and `message`.
Only the message changes.

| Condition                                  | Error                  |
| ------------------------------------------ | ---------------------- |
| Existing output                            | `FileExistsError`      |
| Unknown or ambiguous destination suffix    | `ValueError`           |
| Unknown writer or incompatible destination | `AdapterNotFoundError` |

[Reader lookup](../../../Gotchas/Commands/ReaderWriterLookupErrors.md) retains its own diagnostic.
The change preserves overwrite protection, structured policy details and successful reports.

## Verification

At [the original revision](https://github.com/TryUniCAD/Kit/tree/7034e58a5500b78d31d88c7cb1ba30f018397d9e), an existing output produced only its path in `message`.
The unknown suffix suggested `--to FORMAT` without identifying the discovery command.
All four [recovery cases](../../../../tests/Convert/Commands/Discovery/CliRecoveryTests.py) reproduced missing guidance before the fix.

On macOS with Python 3.14.6, 27 selected CLI process cases passed at [the implementation revision](https://github.com/TryUniCAD/Kit/commit/1d6ed6a2406886c87008e938acce990924973105).
Each corrected invocation wrote Kit JSON from a generated Fusion rectangle and preserved both original files byte for byte.
The checks also covered reader errors, discovery, usage, source aliases, overwrite and policy refusals.
A separate process registered the existing test bundle writer for `.json` alongside the JSON writer.
It refused the ambiguous suffix and wrote the new file after explicit writer selection.

This evidence covers CLI behavior only. B10 user evaluation, native application acceptance and merge-group checks remain separate.
