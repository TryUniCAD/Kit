# One command measures the pending part writer files

`re/tooling/sw2026/RunPartRequests.py` prepares every file in the [request file](../../../../re/solidworks/measurements/2026/PartWriterRequests.json) and can measure them with SOLIDWORKS.
The batch is ready, but it has not been run. The files stay **pending**.

The request file now also lists the new ellipse, rectangle, cut, chamfer and sweep files, the files made with zlib-ng, and one line boss in both directions.

The guarded measurement tool now also records the area of each body and the density of the part.

See the [batch guide](../../../../re/solidworks/records/PartWriterNativeBatch2026.md) for the commands, the 101 sessions and what must be idle first.
