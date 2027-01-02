# The installed CLI can use a different Python version

## Expectation

An operator might expect a successful installation or `kit formats` lookup to establish geometry support.

## Observed behavior

At [the tested revision](https://github.com/TryUniCAD/Kit/commit/6a4bdc643556bae4462dc7558ef0c9dec09db376), Python 3.11.15 installed Kit.
The [sample conversion](../../Tasks/FirstConversion.md) stopped at [geometry validation](../../../src/convert/Commands/Qualified/CheckGeometry.py) before writing.
The same CLI workflow on Python 3.14.6 saved the model.
The shell's default Python can differ from the interpreter in the isolated tool environment.

## Recovery

Run `uv tool list --show-python --show-paths`. Check the interpreter and executable for `unicad-kit`.
Use the [CLI installation procedure](../../Tasks/CommandLine.md#before-you-start) to select Python 3.14 for the tool.
Keep the original file and use an unused destination.
