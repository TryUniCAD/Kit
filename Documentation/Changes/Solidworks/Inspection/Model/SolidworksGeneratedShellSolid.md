# Read a generated inward open shell as a solid

The strict SDK reader now derives a closed material boundary for a rectangular block with one cap removed. The [supported shell](../../Construction/SolidworksSharedShell.md) has one forward Front Plane extrusion and a single inward wall thickness. The two driving dimensions keep separate owners. The shell selects the end cap of the preceding boss.

```python
from convert import open_document

part = open_document("OpenShellCalibration.SLDPRT")
body, = part.bodies
print(body.topology.volume, body.topology.surface_area)
print(body.attributes["solidworks.body_centroid_mm"])
```

This example refers to a research candidate. Use `include_brep=False` for the design alone. No shell is qualified for public native writing or measured interchange export. A full SDK document can retain the original input in its metadata. Its JSON representation is for inspection and replay.

## Geometry

The [reader](../../../../../src/convert/adapters/solidworks/Core/TypedResolved/Geometry/ProveBoss.py) must regenerate every ordered stream from the decoded design, including the cap, depth, wall and feature identities. A saved partition keeps priority. The reader derives no raw Parasolid bytes.

The [solid](../../../../../src/convert/adapters/solidworks/Core/TypedResolved/Geometry/ShellSolid.py) has six outer faces, four inner walls and a cavity floor. The top face has an inner loop. The opening is a hole in the rim, so it contributes no surface area. The floor and four walls give an independent volume and centroid for comparison with the closed boundary. Coordinates use millimetres, area square millimetres and volume cubic millimetres.

The geometry adapts the [upper opening from the cancelled work in #262](https://github.com/TryUniCAD/Kit/blob/89c882da4769c686023b71d128ae37ab8cf89ee7/src/convert/adapters/solidworks/Core/TypedResolved/Shells/Cache/MakeShellBrep.py) through the shared pocket builder. The reader and constructor retain the shared field definitions. Only the [forward stock](../../../../Gotchas/Solidworks/Archive/Shells/UpperCapRequiresForwardStock.md) with one upper opening qualifies. Multiple removals, outward walls, saved shell recovery, rollback and other profiles remain outside this change.

## Evidence

On Windows 11 with CPython 3.13, [SDK e025d1f24a06](https://github.com/TryUniCAD/Kit/commit/e025d1f24a0607a3ed0b8f3ba11f39d7ed27744b) read the ten existing open-shell candidates from [the pending native batch](../../../../../re/solidworks/measurements/2026/PartWriterRequests.json) in strict mode with geometry enabled. Each document passed through typed JSON and internal preparation with the original compressor choice, self reference and epoch. All ten archive digests matched their requests. Both encodings of each design produced the same measures.

| Design | Wall (mm) | Depth (mm) | Volume (mm³) | Area (mm²) | Centroid Z (mm) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Calibration | 2.8 | 28 | 18559.408000 | 13783.120000 | 10.810328 |
| Translated | 4.15 | 36 | 34018.753500 | 17224.580000 | 14.901583 |
| Distinct | 1.875 | 23 | 14392.148438 | 15775.375000 | 7.852969 |
| Gamma | 1.0625 | 9.625 | 4674.701172 | 9040.359375 | 2.615148 |
| Delta | 7.375 | 64.5 | 28701.656250 | 8439.875000 | 31.853681 |

The [full offline readback](../../../../../re/solidworks/measurements/2026/GeneratedSolidReadback01.json) also records the 37 other files from the same packet. In total 47 of 47 SHA-256 digests matched across 30 designs and 52 body instances. The largest relative volume difference from the initial analytic request was below 7 × 10⁻¹⁶. These figures compare Kit outputs with the preparation plan. No fresh SOLIDWORKS session ran. All native requests remain open.

The [integration cases](../../../../../tests/Convert/Solidworks/PartConversion/ShellSolid) exercise both compression modes, the signed loops, continuity of the floor, selection and driver identity, JSON replay and publication refusal. Shared candidate execution is pending.
