# Count the entire drawing edge label

Scanning printable ASCII code units around `@Drawing View` can accept part of a different name. The old scan of `époly5a-1@Drawing View1` yields the model instance `poly5a-1`. A non-ASCII suffix on a view number has the same problem.

All 18 matched labels in the [pinned inventory](../../../../../../re/solidworks/SheetInventory/WindowsDrawingEdgesModern.json) had the archive wide-string marker immediately before a single length byte. Each label occupied 22 UTF-16LE code units with a zero unit immediately after the counted payload. This is the short form of the [archive string grammar](../../../../../../re/solidworks/records/LayoutSchema.md). The common length is an observation. Read the actual count on every record.

Use the [counted reader](../../../../../../src/convert/adapters/solidworks/SheetInventory/Edges/ReadEdgeName.py) and require the complete label to satisfy the supported printable ASCII model and numbered view grammar. End the coordinate search before the string header. Keep the public name offset at the first model character. The [archive cases](../../../../../../tests/Convert/Solidworks/Drawing/Edges/EdgeBlockTests.py) include both non-ASCII boundaries, stale counts and truncated framing.
