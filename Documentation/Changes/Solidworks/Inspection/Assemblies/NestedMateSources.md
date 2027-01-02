# Import nested mates from the selected assembly revision

When Kit resolves a child assembly, the parent now reads its mates from the same retained bytes as the linked document. A save to the child file during import cannot change the mate list after loading that child. A deferred component read still opens the sibling for its mates.

```python
from convert import open_document

model = open_document("Machine.SLDASM", include_brep=False, strict=False)
for diagnostic in model.diagnostics:
    if diagnostic.code.startswith("sldasm."):
        print(diagnostic.code, diagnostic.message)
```

A strict import fails on a missing or unreadable nested source or a requested configuration that disagrees with the saved assembly root. With `strict=False`, the parent can retain the other mates. Inspect the diagnostics before using a partial result.

| Diagnostic | Effect |
| --- | --- |
| `sldasm.nested_mates_missing` | No sibling resolved from the component path. |
| `sldasm.nested_mates_unmapped` | The child could not supply a consistent mate source or owner mapping. The diagnostic identifies the target definition and requested configuration. |
| `sldasm.component_decode_failed` | Component loading failed for the listed definitions. Their mate import cannot fall back to another disk read. |

The [component loader](../../../../../src/convert/adapters/solidworks/Assembly/PartSelections.py) separates requests by file, document type and configuration. It checks each selected view and its digest. The [mate reader](../../../../../src/convert/adapters/solidworks/Assembly/ReadMateSource.py) verifies the retained archive against the linked digest before decoding. The [root check](../../../../../src/convert/adapters/solidworks/Assembly/ReadSavedRoot.py) uses the selected definition's configuration name, falling back to the first saved component tree configuration name if the definition has none. It applies to explicit assembly selections and nested requests. The reader still uses the first saved tree. Switching to another tree, resolving alternate feature and display streams, native editing and writing remain open.

See [reading a child twice](../../../../Gotchas/Conversion/Solidworks/Readers/Assemblies/ReadingAChildTwice.md) and [mapping nested mate owners](NestedMateOwners.md).

## Evidence

The [earlier replay](../../../../../re/solidworks/AssemblyLinks/Replay.json) records 124 mates and 288 mate entities in the parent and three mates and six entities in the child. These figures predate [the source change](https://github.com/TryUniCAD/Kit/commit/a28b4b8ad826b0c9ad6e462eff53fdad8d58d172).

The [shared integration cases](../../../../../tests/Convert/Solidworks/Assembly/MateSources) exercise a missing sibling, a truncated archive and an unavailable configuration. They require the remaining 121 parent mates and 282 entities to survive both partial read modes and JSON reconstruction. A separate process counts file opens while the public SDK imports the linked pair. Offline execution is recorded below. Independent native acceptance remains open.

## Accepted offline delivery

[Scoped approval](https://github.com/TryUniCAD/Kit/pull/1001#pullrequestreview-6586164219) covered excerpts at `9d8b2649004d81bbbbba4867dfc53bc66ebf7bb0`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53203040519) passed at `34ee9fc80b237a0bf35d7e9902976deee84c1e30`. The accepted [main revision](https://github.com/TryUniCAD/Kit/commit/34ee9fc80b237a0bf35d7e9902976deee84c1e30) is `34ee9fc80b237a0bf35d7e9902976deee84c1e30`.

Offline linked child revisions only. All five selected Linux cases passed, including one child read, linked mates and isolation of missing, truncated or configuration-mismatched children. No native session or catalogue qualification.

Linux call records for this scope (5 passed) · [TestReport-1](https://github.com/TryUniCAD/Kit/actions/runs/53203040519/artifacts/18426933695) · [TestReport-2](https://github.com/TryUniCAD/Kit/actions/runs/53203040519/artifacts/18426663228) · [TestReport-16](https://github.com/TryUniCAD/Kit/actions/runs/53203040519/artifacts/18426332967) · [TestReport-35](https://github.com/TryUniCAD/Kit/actions/runs/53203040519/artifacts/18427615398) · [TestReport-42](https://github.com/TryUniCAD/Kit/actions/runs/53203040519/artifacts/18426673015)
