# An at sign in a component name can conceal the next group of faces

A display label can contain more than one at sign. A component named `A@B` can have a numbered label `A@B-1@Old` in the display cache while the component tree now names the assembly `New`.

Looking for an exact current label misses the second record. Treating every at sign as a parent delimiter also fails. With neither boundary the face offset search assigns the next group of triangles to the previous component. A partial read can then return a mesh with the wrong shape, even if it correctly reports an unavailable component.

Use known instance names to detect a record start before looking up its owner. A standalone cache without an instance index uses a numbered prefix to separate the records. The boundary alone cannot identify a definition. Require a consistent exact expanded path for this ambiguous spelling and leave its faces unassigned when the old caption prevents that match.

The [assembly contrasts](../../../../../../tests/Convert/Solidworks/Assembly/MeshOwners/MeshOwnerTests.py) use a renamed caption and a second label with unchanged face data. They compare the first mesh in full. These variants are controlled changes to the disclosed cam file. The original source itself has two historical captions and no embedded at sign in either local name.
