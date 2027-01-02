# Display captions can outlive an assembly rename

A full display path looks like a generated component label. In the [pinned cam assembly](../../../../../Changes/Solidworks/Inspection/Assemblies/AssemblyMeshOwners.md#evidence), both mesh paths end in `@Ensamblaje4`. The expanded occurrence labels end in `@ENSAMBLAJE DE SEGURO DE ARBOL DE LEVAS`. Requiring the current full label would lose both meshes.

Using the last definition with a matching full label is also unsafe. Two references can point to different parts while spelling the same label. If no external document was available, the old lookup could let one part borrow another's geometry and satisfy strict coverage.

Resolve the local name under each parent and require a unique definition at every segment. A direct full-label lookup must agree whenever present. Repeated links to the same definition are sufficient for reusable mesh data. A mate still needs a particular occurrence. The [contrasts](../../../../../../tests/Convert/Solidworks/Assembly/MeshOwners/MeshCamInputs.py) preserve the original mate targets and display geometry.
