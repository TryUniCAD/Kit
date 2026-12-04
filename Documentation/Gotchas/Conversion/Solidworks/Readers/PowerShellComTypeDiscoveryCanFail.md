# PowerShell COM type discovery can fail before a member call

## Expectation

A SOLIDWORKS object returned by the typed owned-session helper appears ready for direct PowerShell method calls.

## Observed behavior

The first direct `GetDocumentCount()` call failed with `TYPE_E_ELEMENTNOTFOUND` (`0x8002802B`).
The stack identifies PowerShell `GetITypeInfoFromIDispatch` discovery.
The owned-session helper had already attached successfully through the exact-build interop interfaces.
The failure occurred before the source document opened.

## Workaround and limits

Keep native member calls inside compiled code that uses the installed interop interfaces.
Return plain dictionaries to PowerShell for receipt handling.
Record the actual native retry result before claiming that compilation repaired application behavior.
Preserve the failed receipt and verify owned-process cleanup.
The typed retry completed with exit code zero and recorded all requested inventories for the bound source.

The [probe finding](../../../../../re/solidworks/CatalogueEvidence/GeneratedKeywordName.md#first-probe-failure-and-repair) records the failed script revision and receipt identity.
