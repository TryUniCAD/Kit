# ACT type codes can move between saves

## Expectation

A comparison keyed by numeric type code and object ID might treat a changed code as a replacement record.

## Observation

In the [circular pattern pair](../../../../../../re/Fusion/ActExtent/Evidence/Report.json), all ten numeric type codes changed.
The last object retained ID 9 and its resolved revision class. Its type code moved from 256 to 262.
Both headers occupy 15 bytes. Each payload has a six-byte frame, a 368-byte map and a 14-byte identifier.
Only the indexed payload length grew to 390 bytes in the edit. The typed payload still occupies 388 bytes.

## Workaround

Resolve each code with the metadata from its own archive.
Match ordered object IDs, class GUIDs and primary flags. Check schema lineage, member encoding and header widths independently.
The [comparison](../../../../../../re/Fusion/ActExtent/Extents.py) also checks persistent body identities when available.
The offset baseline and a separate control share target `0_269` and bulk size, but their body UUIDs differ.
