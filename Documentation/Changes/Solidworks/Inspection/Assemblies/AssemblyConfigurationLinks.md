# Resolve linked SOLIDWORKS parts by configuration

When two assembly definitions reference the same part, their requested
configurations determine which document supplies their bodies. Kit groups
the definitions by resolved path and exact configuration name. Repeated
requests for the same selection share a document. Each distinct named
selection must match the single active configuration of its loaded part.
An empty name still requests the reader's default.

Open the assembly with its referenced parts available under the search root.
Use the definition's document ID to find the corresponding view.

```python
from convert import open_document

model = open_document("Machine.SLDASM")
assembly = model.assembly
by_id = {entry.id: entry.document for entry in assembly.documents}
for definition in assembly.definitions:
    if definition.document_id:
        part = by_id[definition.document_id]
        print(definition.name, definition.configuration_name, part.source.sha256)
```

Different views can have identical file digests. The [link owner](../../../../../src/convert/adapters/solidworks/Assembly/PartSelections.py)
disambiguates colliding document IDs using the smallest native definition
ID in each group. Unique IDs keep their previous spelling. Linked counts
reflect loaded document views. When a named part configuration is missing,
a strict read fails. With `strict=False`, the affected definitions have no
document or body links and report `source_resolved=False`. Other valid
selections can still load. See [shared part references](../../../../Gotchas/Conversion/Solidworks/Readers/Assemblies/SharedComponentConfigurations.md).

## Evidence and limits

The [SDK cases](../../../../../tests/Convert/Solidworks/Assembly/PartConfigTests.py)
repack the component tree of a [pinned assembly](../../../../../re/automation/Corpus.json).
They exercise the [measured single-configuration part](../../../../../re/solidworks/measurements/2026/LiteralPartTextPhysical01.json),
repeated selections, byte-identical copies, missing selections in both orders
and JSON reconstruction after removing the inputs. A second selectable
configuration uses an embedded Kit document. The repacked controls are
reader inputs only. See the accepted delivery below.

This change does not establish a native part with two independently
measured configurations, configuration-specific changes in body geometry,
occurrence overrides, nested assembly switching, mates or assembly writing.

## Accepted offline delivery

[Scoped approval](https://github.com/TryUniCAD/Kit/pull/984#pullrequestreview-6585447241) covered excerpts at `00aca1178bfd4958afaccbf7b70f61da63590447`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53184935905) passed at `a0d498d74144f7be0dcb7dd6a00b7312aeedd184`. The accepted [main revision](https://github.com/TryUniCAD/Kit/commit/a0d498d74144f7be0dcb7dd6a00b7312aeedd184) is `a0d498d74144f7be0dcb7dd6a00b7312aeedd184`.

Offline assembly configuration selection only. All five selected Linux cases passed, including repeated paths, embedded views and isolated missing configurations. No new native session or catalogue qualification.

Linux call records for this scope (5 passed) · [TestReport-12](https://github.com/TryUniCAD/Kit/actions/runs/53184935905/artifacts/18419337720) · [TestReport-14](https://github.com/TryUniCAD/Kit/actions/runs/53184935905/artifacts/18420750266) · [TestReport-17](https://github.com/TryUniCAD/Kit/actions/runs/53184935905/artifacts/18419803700) · [TestReport-44](https://github.com/TryUniCAD/Kit/actions/runs/53184935905/artifacts/18420405271) · [TestReport-45](https://github.com/TryUniCAD/Kit/actions/runs/53184935905/artifacts/18419477428)
