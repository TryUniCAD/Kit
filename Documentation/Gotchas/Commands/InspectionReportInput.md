# An inspection report is not a model

## Expectation

An operator might pass any JSON output from Kit to `kit convert`.

## Observed behavior

The [neutral decoder](../../../src/convert/Commands/DecodeFile.py) places a document inside a `kit.decode` report.
Even a strict report with `partial` set to `false` fails as conversion input.
The conversion report printed by `--json` also has a different purpose. It describes the write.

On the [tested revision](https://github.com/TryUniCAD/Kit/commit/6a4bdc643556bae4462dc7558ef0c9dec09db376), both strict and partial inspection reports produced `TypeError`.
Neither attempt published a model.

## Recovery

Use the original source or the destination model saved by `kit convert`.
For an inspection report, use a separate unused name with `-o FILE`.
Follow the [sample conversion](../../Tasks/FirstConversion.md) to compare the outputs.
