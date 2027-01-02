# Reader and writer lookup share an error name

## Expectation

A caller might use `AdapterNotFoundError` to decide when to suggest `--to FORMAT`.

## Actual behavior

Both [registry lookups](../../../src/convert/adapters/registry/RegistryCatalogApi.py) raise the same exception type.
An unknown `--from` identifier can fail before the writer lookup.
Changing the destination cannot correct that failure.

## Workaround

Read the diagnostic to identify the failed operation.
Use `kit formats` to check the reader for `--from` or the writer for `--to`.
The [process cases](../../../tests/Convert/Commands/Discovery/CliRecoveryTests.py) check that an unknown reader retains its original message.
