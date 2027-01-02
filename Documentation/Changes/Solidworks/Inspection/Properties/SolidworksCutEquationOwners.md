# Empty properties on centered SOLIDWORKS cuts

Strict SDK reads and `kit decode` can now retain empty property ownership
on the version-19000 centered rectangular cut. When the general configuration
reader encounters an unsupported body, the property reader can use the typed
two-equation configuration and resolved cut readers. Both must reach their
stream ends. The directory, model header, active configuration, key-zero
empty file and cut-list manager, summary and both property bags must agree.
Populated bags remain outside this additional path. The ordinary manager and
configuration readers retain their original admission rules.

The [process regression](../../../../../re/tooling/sw2026/part_text/CheckCutOwners.py)
checks all 11 receipt-pinned P04 archives, including edits, YZ support,
through-all and inch display. Appending a byte to the property manager,
configuration or resolved features separately withheld the owner in each
case. The P02 and P04 public process tests passed together.

On two other Run34 cases, all 22 property results changed from unsupported
to complete. After excluding property fields, the property diagnostic and
the derived semantic digest, every remaining neutral document hash matched.
This covers empty property inspection only. Native reconstruction and
complete feature qualification remain open.

[Configuration reader boundary](../../../../Gotchas/Conversion/Solidworks/Archive/Properties/CutRelationsRequireTypedConfiguration.md)
