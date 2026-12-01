# SOLIDWORKS assembly tessellation control

Pass `include_tessellation=False` to `convert.open_document` to omit meshes
from a SOLIDWORKS assembly. This also removes mesh references from component
definitions and applies the option to linked documents. The assembly reports
zero returned meshes and omits the tessellation capability.

The reader still checks native cache evidence when deciding whether it can
inspect a component without its external source. Component source resolution,
diagnostics, and other returned data follow their existing rules. Leave
`include_tessellation` enabled if the caller needs cached display geometry.

Three focused SDK integration cases passed with Python 3.14.6. Two cases read a
tracked native assembly by path and from bytes. They verify mesh omission,
neutral document validation, and unchanged component resolution evidence. The
third case verifies mesh omission in a linked assembly with its own cache.

See the [SDK options](../../../../Reference/Overview/ApiReference.md) and the
[cache evidence gotcha](../../../../Gotchas/Conversion/Solidworks/Readers/AssemblyTessellationOptOut.md).

The embedded `Kit/Interchange` reader path now clears component-definition mesh references through the shared recursive document filter. This covers linked embedded assemblies as well as the native assembly path. New SDK/archive integration cases embed existing source documents without donor templates and require default strict reads, mesh omission, unchanged component instances and valid references throughout linked assemblies. They do not establish native CAD conversion acceptance. Current-head remote results remain pending.

The two new embedded/archive SDK cases passed in 23.94 seconds with the task checkout explicitly selected on `PYTHONPATH`. The same cases first reproduced the original missing-mesh validation failures through an unchanged filter in a different editable checkout. Scoped Pyright passed. [Editable checkout gotcha](../../../../Gotchas/Development/Worktrees/SharedUvEditablePath.md). Fresh remote CI and configured approval remain required.

At code revision `36f6ef7b1e`, all five selected SDK/archive integration cases passed in 26.17 seconds: path, isolated bytes, linked native assembly, embedded assembly and linked embedded assembly. Fifteen unrelated cases were deselected. This verifies the bounded offline reader behavior, not native CAD conversion acceptance.

Embedded and linked assembly filtering now resets an existing assembly_mesh_count metadata field when tessellation is omitted. The public archive-reader integration cases assert that the original count matches the retained mesh collection and every filtered assembly reports zero. Static formatting, typing and steering are verified locally; fresh remote review, archive execution and native queue acceptance remain pending. This is inspection filtering, not native CAD output qualification.
