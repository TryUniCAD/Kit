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
reader inputs only. Candidate execution is pending.

This change does not establish a native part with two independently
measured configurations, configuration-specific changes in body geometry,
occurrence overrides, nested assembly switching, mates or assembly writing.
