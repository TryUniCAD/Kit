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

The original replay predates this reader change. The offline result follows below. Native acceptance remains outstanding. Repacked test inputs do not qualify a SOLIDWORKS writer or prove behavior on independently authored duplicate-name assemblies.

## Accepted offline delivery

[Scoped approval](https://github.com/TryUniCAD/Kit/pull/986#pullrequestreview-6585610916) covered excerpts at `0d7e7520fd8395e7902cdadd890b08da3f19b47f`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53189194286) passed at `0af1d79bd79db82faa354ede96c50fd07f7c06c0`. The accepted [main revision](https://github.com/TryUniCAD/Kit/commit/0af1d79bd79db82faa354ede96c50fd07f7c06c0) is `0af1d79bd79db82faa354ede96c50fd07f7c06c0`.

Offline nested mate mapping only. Four selected Linux cases passed, preserving all 124 mates and 288 entities on the duplicate-name control and isolating conflicting, ambiguous and case-only child references. No new native session or catalogue qualification.

Linux call records for this scope (4 passed) · [TestReport-2](https://github.com/TryUniCAD/Kit/actions/runs/53189194286/artifacts/18421427403) · [TestReport-5](https://github.com/TryUniCAD/Kit/actions/runs/53189194286/artifacts/18420708368) · [TestReport-20](https://github.com/TryUniCAD/Kit/actions/runs/53189194286/artifacts/18421202977) · [TestReport-45](https://github.com/TryUniCAD/Kit/actions/runs/53189194286/artifacts/18420962734)
