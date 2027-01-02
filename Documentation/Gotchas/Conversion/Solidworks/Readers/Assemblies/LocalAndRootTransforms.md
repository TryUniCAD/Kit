# A local transform can put every copy at the same point

A shared subassembly has one stored edge per child. Its two placements can put that child in different places even though the edge's ID and local transform match. Looking up the last occurrence ID alone loses the enclosing placement. Adding translations also fails when the enclosing axes rotate.

Use the complete [placement path](../../../../../Changes/Solidworks/Inspection/Assemblies/AssemblyWorldPlacements.md). For example, rotating local displacement `(10, 20, 30)` about positive Z by 90 degrees gives `(-20, 10, 30)`. A parent translated by `(-50, 25, 60)` then puts that origin at `(-70, 35, 90)` in millimetres. [The repeated component case](../../../../../../tests/Convert/Solidworks/Assembly/Placement/WorldReadTests.py) checks this position and another parent with different axes. The SDK has already converted native translation to millimetres.
