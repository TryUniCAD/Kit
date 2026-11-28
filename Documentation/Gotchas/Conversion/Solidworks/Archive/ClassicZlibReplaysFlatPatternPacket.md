# Exact flat-pattern replay depends on the zlib backend

The disclosed SOLIDWORKS 2026 SP04.1 cover cache contains 4,493 uncompressed native Parasolid bytes. Classic zlib 1.3.1 at level 1 reproduces the 2,213 compressed bytes. The workspace's zlib-ng backend compresses the same bytes into 2,678 bytes at the same level. Both outputs inflate identically and retain the same eight-zero-byte wrapper trailer.

For this exact replay, use classic zlib 1.3.1 and check the receipt's `compression_runtime`. CPython 3.13.0 provided that runtime in the recorded process. The integrated probe keeps exact uncompressed and framed results separate and exits 2 when the archive store differs. [Measured results](../../../../../re/solidworks/records/SheetMetalLegacyLinked2026.md#exact-individual-body-transmit-replay)
