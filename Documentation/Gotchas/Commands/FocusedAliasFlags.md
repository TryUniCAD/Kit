# A focused lookup inherited the primary writer flag

## Expectation

The `write` flag from `kit formats solidworks.sldasm --json` should match the registry lookup for that name.

## Observed behavior

At `7034e58a5500b78d31d88c7cb1ba30f018397d9e`, the installed command returned `write` true and an empty `write_aliases` list.
The registry raised `AdapterNotFoundError` for the assembly writer.
The filter matched a reader alias, then checked for a writer under the primary part identifier.

## Workaround

On earlier installations, check the selected alias against `write_aliases` when that field is present.
An empty list excludes all writer aliases.
The [corrected lookup](../../Changes/Commands/Discovery/FormatInventory.md) checks each direction separately.
The primary identifier and extension lists still describe the adapter.
