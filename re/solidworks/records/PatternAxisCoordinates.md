# Reference axis endpoints and pattern directions

Reader baseline `f9b8e21a216719b063d062441063c65b7a3b4ff4`.

## Confirmed in native captures

`Contents/Config-0-ResolvedFeatures` stores the reference axis as an Axis
feature. Its axis-data child starts with two XYZ points as six little-endian
doubles in metres. The remaining eight doubles hold two stations, the unit
direction and the line origin. The start is origin minus the first station
times the direction. The end uses origin plus the second station times the
direction. The axis feature also saves an exact copy of the first point 38
bytes before the child's class token.

| Registry recipe | Axis-data class | First point in one baseline | Last point in that baseline | Payload offset |
| --- | --- | --- | --- | --- |
| `pattern-linear` | `moPlaneInterAxisData_c` | (0.042, 0, 0) | (-0.002, 0, 0) | 27697 |
| `pattern-circular` | `moPlaneInterAxisData_c` | (0, 0, -0.0005) | (0, 0, 0.0105) | 20886 |
| `ref-axis` | `moTwoPtsAxisData_c` | (0.04, 0, 0) | (0.04, 0, 0.01) | 15403 |

The two pattern receipts identify their selected direction as the separate
`PatternAxis` feature. The `moLineRef_w` child begins with a
`moCompRefAxis_c` component reference. The local feature ID is an unsigned
32-bit word 85 bytes after its class declaration ends. The line reference
saves its own origin, direction and station interval. The pattern link is
accepted when the ID resolves to an earlier axis and the directed line
evaluates to the independently saved endpoint pair.

## Partial format coverage

The same axis body appears on externally saved surface-derived axes. Reused
axis-data classes have a two-byte class reference in place of the declaration.
The copied coordinate and the line equation bound that form independently.

The `moLineRef_w` line tail follows three signed `-12345` fields and a
zero word. In sampled line references, the station interval begins 32 bytes
after the first sentinel at layout words 9000 and 11000, and 36 bytes after it
at layout word 19000. Two stations precede the line origin and unit direction.
`CULATA_DERECHO.SLDPRT` and `MULTIPLE DE ADMISIÓN.SLDPRT` exercise the
line form without a separately declared reference axis. The endpoints for
these line references are evaluated from the saved stations and pose. These
external samples lack vendor measurement sidecars.

Repeated pattern reference classes, cross-component axes, and unresolved
line frames require further independent evidence.
