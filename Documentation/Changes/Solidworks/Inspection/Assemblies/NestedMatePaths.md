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

## Accepted offline delivery

[Scoped approval](https://github.com/TryUniCAD/Kit/pull/1020#pullrequestreview-6587753059) covered excerpts at `90703c5c7c63b8b1d17d7458676358215d81ff6e`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53242026412) passed at `c6437e861ebe025403701e71b44b9f97fbea4e76`. The accepted [main revision](https://github.com/TryUniCAD/Kit/commit/c6437e861ebe025403701e71b44b9f97fbea4e76) is `c6437e861ebe025403701e71b44b9f97fbea4e76`.

All six Linux mate source cases passed including the new nested alias and ambiguous path case. The wider assembly selection passed 22 calls with 15 skipped for absent external corpora (8 random, 6 conrod, 1 companion). First candidate fda213035074bbfa172f4cdd22f356b5b61262df failed CheckWinLogs on Windows. The same case passed in the fresh candidate in 7.78 s (https://github.com/TryUniCAD/Kit/actions/runs/53242026412/artifacts/18443570516). No native session or catalogue qualification.

Linux call records for this scope (6 passed) · [TestReport-6](https://github.com/TryUniCAD/Kit/actions/runs/53242026412/artifacts/18443335959) · [TestReport-14](https://github.com/TryUniCAD/Kit/actions/runs/53242026412/artifacts/18442952006) · [TestReport-15](https://github.com/TryUniCAD/Kit/actions/runs/53242026412/artifacts/18442049000) · [TestReport-23](https://github.com/TryUniCAD/Kit/actions/runs/53242026412/artifacts/18443351733) · [TestReport-28](https://github.com/TryUniCAD/Kit/actions/runs/53242026412/artifacts/18443486149) · [TestReport-35](https://github.com/TryUniCAD/Kit/actions/runs/53242026412/artifacts/18442928384)
