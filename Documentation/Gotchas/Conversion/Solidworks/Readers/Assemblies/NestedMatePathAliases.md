# Unique occurrence IDs can still leave a nested mate path ambiguous

## Expectation

A one-to-one mapping between a subassembly's references and the parent tree uniquely identifies the target of every child mate.

## Actual behavior

A saved component segment can use a bare occurrence name or a name with its reference number. Two occurrences can have distinct reference numbers and feature IDs but the same bare label. The definition and item maps can succeed before the mate lookup detects the collision. A deferred read used to perform this lookup after the source error handler, so even a partial read could lose all parent results.

## Handling

Resolve each path under its current owner within the child source error handler. Retain all matching occurrences in the index. On a collision, preserve the strict error or omit that source from partial results. A linked read can encounter the same error while loading the child as its own root. Inspect both component and nested-mate diagnostics.

[Implementation and candidate case](../../../../../Changes/Solidworks/Inspection/Assemblies/NestedMatePaths.md#evidence)
