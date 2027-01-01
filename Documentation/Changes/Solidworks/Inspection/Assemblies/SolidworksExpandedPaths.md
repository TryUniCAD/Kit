# Expanded SOLIDWORKS assembly paths

Inspect each placement of a repeated component through the assembly attributes. The path of an occurrence now follows the component tree even when two names look like the same numbered label.

```python
from convert import open_document

model = open_document("Machine.SLDASM", include_tessellation=False)
attributes = model.assembly.attributes
for occurrence in attributes["flattened_occurrences"]:
    print(occurrence["instance_path"], occurrence["path"])
for placement in attributes["flattened_mate_occurrences"]:
    print(placement["mate_id"], placement["owner_instance_path"])
```

The root owns mates at the empty path. A direct component has a one-element path. Each additional level appends a local occurrence ID. A repeated subassembly shares the same definition and local children across placements. The chain includes each distinct parent instance.

The [path builder](../../../../../src/convert/adapters/solidworks/Assembly/InstanceChains.py) follows the native expansion in parent-first order. It retains the preceding branch up to each row's depth, checks the owning and referenced definitions and appends the local ID. Repeated occurrence IDs in the source instance table and impossible branch transitions fail the read. The [adapter](../../../../../src/convert/adapters/solidworks/Core/Adapter.py) uses these chains for both sets of records.

Display paths remain available for presentation. Their spelling cannot uniquely identify a placement. This change leaves decoding of explicit native mate references, display mesh lookup and [nested source mapping](NestedMateOwners.md) separate. See [overlapping labels](../../../../Gotchas/Conversion/Solidworks/Readers/Assemblies/ExpandedLabelsCollide.md).

## Evidence

The [earlier replay](../../../../../re/solidworks/AssemblyLinks/Replay.json) records 124 mates and 288 mate entities in the parent and three mates in its child. It predates the new path calculation at [`d90faa882df9`](https://github.com/TryUniCAD/Kit/commit/d90faa882df972e92161698aa92dcc152c2ce8fa).

The [integration cases](../../../../../tests/Convert/Solidworks/Assembly/Expanded/OwnerPathTests.py) append two placements of the same child under names that overlap a numbered sibling or contain a separator. Each case requires six additional occurrence rows, six additional mate placements, unchanged original rows and the same paths after JSON reconstruction without the input files. The repacked controls exercise SDK behavior only. Offline execution is recorded below. Independent native acceptance remains open.

The [first candidate](https://github.com/TryUniCAD/Kit/actions/runs/53193281035/job/164723807714) failed the combined planning review case. The [planning note](../../../../Gotchas/Ci/Testing/PlanningReviewCombinedInputs.md) documents the whitespace reduction and preservation of the parsed SDK task records. The review limits, generated reconstruction and source coverage requirements are unchanged.

## Accepted offline delivery

[Scoped approval](https://github.com/TryUniCAD/Kit/pull/1000#pullrequestreview-6586034612) covered excerpts at `93a0696e43d050fcffe705fe5e4c168db8a16376`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53199706246) passed at `9bf5c1dbb704f0d1277fe64cf373f8c86999154a`. The accepted [main revision](https://github.com/TryUniCAD/Kit/commit/9bf5c1dbb704f0d1277fe64cf373f8c86999154a) is `9bf5c1dbb704f0d1277fe64cf373f8c86999154a`.

Offline expanded paths only. Both selected Linux cases passed, preserving native instance chains for overlapping labels and names containing separators. No new native session or catalogue qualification.

Linux call records for this scope (2 passed) · [TestReport-14](https://github.com/TryUniCAD/Kit/actions/runs/53199706246/artifacts/18425971534) · [TestReport-44](https://github.com/TryUniCAD/Kit/actions/runs/53199706246/artifacts/18425842074)
