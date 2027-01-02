# Locate expanded SOLIDWORKS components in the root assembly

Use [WorldPlacements](../../../../../src/convert/adapters/solidworks/Assembly/Placement/WorldPlacements.py) on a decoded millimetre assembly. It returns one immutable record per expanded occurrence in native tree order. The query also accepts a JSON round trip of that document. It does not open files.

```python
from convert import open_document
from convert.adapters.solidworks.Assembly.Placement.WorldPlacements import WorldPlacements

document = open_document("Frame.SLDASM", include_tessellation=False)
for placement in WorldPlacements(document):
    print(placement.InstancePath, placement.WorldValue.TransformPoint((0.0, 0.0, 0.0)))
```

Choose the complete [instance path](SolidworksExpandedPaths.md). Its last ID identifies the local occurrence, which can recur under several parents. `OwnerDefinitionId` and `DefinitionId` identify the parent and selected child definitions. `ConfigurationName` and `ConfigurationId` retain the occurrence's selection. A native configuration ID such as `"0"` can have a different representation in the linked document.

`LocalValue` maps child coordinates to its immediate parent. `WorldValue` maps them to the assembly root. Both are row-major homogeneous matrices acting on column points, with translations in millimetres. Each step multiplies the parent's accumulated matrix by the child's local matrix. The query preserves occurrences with stored hidden or suppressed flags. `LocalHidden` and `LocalSuppressed` describe one occurrence. `PathHidden` and `PathSuppressed` include all ancestors. These flags alone cannot determine rendered visibility or solved geometry.

The query requires complete, ordered occurrence records and unambiguous owner and target IDs. It raises `ValueError` on path inconsistencies, cycles, flexible placements, or invalid results. Each rotation must be finite and proper with absolute tolerance `1e-12` on row dot products and determinant. The affine bottom row must be exact. Inspect the document diagnostics for missing references even when every placement is available.

## Evidence

[Earlier nested readback](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/solidworks/records/SdkNestedColdReadback2026.md) records the source conventions and [matrix composition](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/tooling/sw2026/nested_publication/MeasureNestedReadback.py#L311-L338). That observation belongs to its original revision.

Windows SDK a9787c78772202e73e91ba8c2fceb1b50b65673e read the two disclosed V8 assemblies on Python 3.13.0 and 3.14.6. The parent had 113 instances with 131 placements, 20 nested and all 20 distinct from their local matrices. The child alone had two placements. Both retained all positions after JSON with identical placement exports across runtimes. Partial inputs, 12 and 3 diagnostics respectively. Candidate execution is pending. No new SOLIDWORKS session, independent holdout, assembly writing or native qualification.

Only the two [disclosed files](../../../../../tests/Convert/Solidworks/Assembly/NestedInputs.py) were present. The import used `strict=False`, `include_brep=False` and `include_tessellation=False`. In the parent, 10 occurrences of the same assembly own two children each. The module paths share local child IDs. The export used UTF-8 JSON with two-space indentation and no trailing newline.

| Source | Placement rows | Placement JSON SHA-256 |
| --- | ---: | --- |
| ENSAMBLE 3_IZQUIERDO.SLDASM | 131 | `78e35f0a00bb2e246279b0221f170e7b5da672c1c9e0a7595d870fdd32f4aff7` |
| ENSAMBLAJE DE SEGURO DE ARBOL DE LEVAS.SLDASM | 2 | `9e90dedf8cb639c75607ebb0d0ad9bb2fe542c8050987126aa54a041bf7e0547` |

The [integration cases](../../../../../tests/Convert/Solidworks/Assembly/Placement) add repeated components with noncommuting rotations and displacements, remove the input files, compare independent expected matrices, and challenge identity, ownership, matrix validity and flag inheritance. This work does not solve mates, rebuild shapes, or qualify another configuration.
