# The resolved environment reference has no local name body

A resolved feature usually supplies its own name record.
For the [configuration environment](../../../../re/solidworks/WriterResearch/ConfigEnvironment.md), the resolved root can instead reference a folder that the configuration already serialized.
Using the reference offset would attribute the name to a tag in the wrong stream.

Check that the indexed root is the configuration folder itself and that its name node lies inside the folder.
Use the folder span only when the public row agrees.
Keep the existing order when attaching that span. Sorting by the new offset moves the row.
