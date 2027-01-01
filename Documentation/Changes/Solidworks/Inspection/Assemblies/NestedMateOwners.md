# Resolve nested SOLIDWORKS mates across repeated component names

A subassembly can use a bearing with the same filename and configuration as another part in the parent assembly. The parent still records which component belongs to each occurrence. Kit now uses that information to attach the subassembly's mates when a filename alone cannot identify the component.

Open the root assembly with its sibling assemblies present. The existing SDK call is unchanged.

```python
from convert import open_document

model = open_document("Machine.SLDASM", include_tessellation=False)
for entity in model.assembly.mate_entities:
    print(entity.owner_definition_id, entity.instance_path)
```

The [resolver](../../../../../src/convert/adapters/solidworks/Assembly/NestedOwners.py) starts with the linked root and unique matches on filename, configuration and document type. An occurrence under a resolved owner narrows the possible child definitions using its name, reference number and feature ID. The reader checks all occurrences, including repeated uses of one part. Distinct local definitions or occurrences cannot collapse onto a shared parent ID.

Part configuration names must match exactly, even when the SDK defers loading parts. An inconsistent or ambiguous mapping fails strict mode. With `strict=False`, the affected sibling's mates are omitted and the reader reports `sldasm.nested_mates_unmapped`. File discovery, part loading, configuration switching, mate decoding and writing are unchanged. See [duplicate names](../../../../Gotchas/Conversion/Solidworks/Readers/Assemblies/NestedMateNames.md).

## Evidence

The [earlier replay](../../../../../re/solidworks/AssemblyLinks/Replay.json) records 124 mates and 288 mate entities in the parent control and three mates and six entities in its child. The [SDK cases](../../../../../tests/Convert/Solidworks/Assembly/NestedMateTests.py) compare the parent with a repacked pair using equal part filenames in different directories. They preserve the original mate streams, defer external part reads and compare the mate and entity records again after deleting the files and reconstructing the JSON. Separate contrasts introduce an unmatched occurrence, an unplaced ambiguous definition and a change of case confined to the nested part configuration.

The original replay predates this reader change. Candidate execution and native acceptance remain outstanding. Repacked test inputs do not qualify a SOLIDWORKS writer or prove behavior on independently authored duplicate-name assemblies.
