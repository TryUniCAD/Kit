# The extrude class depends on the existing body

SOLIDWORKS does not save every extrude as `moExtrusion_c`. The first extrude of a body uses `moExtrusion_c`. An extrude into an existing body uses `moICE_c`, which the native feature tree calls `ICE`.

- Do not read `moICE_c` as a cut. It holds a boss or a cut. The `f810` flag was 0 for a measured boss and 1 for a measured cut. It was -1 on the plain class.
- That meaning rests on three measured pattern seeds and the loader. Treat other flag values as unknown.
- An extrude up to a plane has no depth dimension. The end specification stores the solved distance in `fa0`.
- Do not use the last five integers of the end specification. They look like uninitialised memory.
- Do not use the cached box centre as a check. After a plane edit it still held the earlier value.

See the [change record](../../../Changes/Solidworks/Archive/Features/SavedExtrudeRecords.md) for the evidence and limits.
