# Isolate ambiguous mate paths in linked SOLIDWORKS assemblies

## Reading an assembly

Use [the existing nested assembly reader](NestedMateSources.md) with `strict=False` when a parent with incomplete child data is useful. Inspect `document.diagnostics` before using its mate set.

A child can pass the [definition and occurrence checks](NestedMateOwners.md) and still contain a mate label that names two instances. The importer previously discovered this after admitting the child and could fail the entire partial read. It now resolves the distinct mate paths under each source's own owners before emitting any of that source's payloads, entities, groups or rules.

- A strict read still rejects a collision.
- A deferred partial read reports `sldasm.nested_mates_unmapped` with the child definition, configuration and conflicting segment.
- When the child itself cannot load as a linked document, `sldasm.component_decode_failed` carries the underlying error. The parent also reports the missing mapping. The reader cannot fall back to a second disk read.
- The other sources retain their original identities. JSON serialization does not reload the failed child.

## Evidence

[Implementation at `0c2f73c68444db74387fb53709a351fc70498e97`](https://github.com/TryUniCAD/Kit/commit/0c2f73c68444db74387fb53709a351fc70498e97) uses the same [owner and alias index](../../../../../src/convert/adapters/solidworks/Assembly/MatePaths.py) for mate lookup and display fallback.
The [candidate case](../../../../../tests/Convert/Solidworks/Assembly/MateSources/AliasPathTests.py) uses the [existing pinned pair](../../../../../tests/Convert/Solidworks/Assembly/NestedInputs.py). A [test-only change](../../../../../tests/Convert/Solidworks/Assembly/MateSources/StageAlias.py) introduces one unique alias, then a second reference with the same bare name. A valid read must retain 124 mates and 288 entities. After the collision the parent must retain exactly 121 mates and 282 entities, the same payloads and groups as a parent-only read, and the diagnostic after JSON restoration. Execution is pending on the shared queue.

The previously disclosed pair also appears in the corpus holdout inventory. This reuse for regression coverage supplies no independent generalization evidence.

## Limits

Ambiguity in the root still fails the read. The change leaves the treatment of empty and unmatched component strings unchanged. It does not interpret new persistent references, switch configurations, solve constraints, write an assembly or establish native acceptance.
