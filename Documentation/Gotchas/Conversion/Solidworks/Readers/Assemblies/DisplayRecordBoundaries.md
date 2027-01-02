# A slash in a component name can hide a display record

The display reader must keep the faces of consecutive components separate.
An instance named `A/B` can produce the exact expanded label `A/B-1@Root`.
Splitting that label at each slash leaves `A` without a parent caption.

The [display reader](../../../../../../src/convert/adapters/solidworks/Core/Display.py) previously skipped such a label before the mesh owner lookup.
The reader assigns each face to the last record that starts before the face.
Skipping the second label can therefore add its triangles to the first component.

Use the expanded component tree to recognize the record boundary even if the label has multiple owners.
Check the numbered name under each original parent before assigning the mesh.
A sibling named `A/B-1` can match the same local label even with a different reference number.
Reject the mesh if the matches identify different definitions.

The [SDK cases](../../../../../../tests/Convert/Solidworks/Assembly/MeshOwners/MeshOwnerTests.py) change the second label and compare the entire first mesh with the original.
The [fixture](../../../../../../tests/Convert/Solidworks/Assembly/MeshOwners/MeshCamInputs.py) preserves the length of the label and every face offset.
See the [source and verification limits](../../../../../Changes/Solidworks/Inspection/Assemblies/AssemblyMeshOwners.md#evidence).

A renamed assembly can retain `A/B-1@OldRoot` in the display cache while the expanded tree has `A/B-1@NewRoot`. Checking only the exact path misses that boundary. In an assembly read, split between the owner caption and the next instance. Keep the slash before the first `@` inside the instance name and apply the same local ambiguity checks.
