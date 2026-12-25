# Saved reference geometry and linked dimensions

The saved typed reader now follows these reference features in the ResolvedFeatures stream:

- `moRefAxis_c` through two points
- `moCoordSys_c` with an origin and two edge directions
- `moRefPoint_c` at a face centre or along an edge
- planes through three points (`moRefThreePtsData_c`) and planes at a point normal to an edge (`moPerLinePtRefPlnData_c`)
- their point, edge, face and vertex references

The configuration stream also reads mate reference folders (`moMateReferenceGroupFolder_c`, `moPosGroupFolder_c`), `moFtrFolder_c`, and shared feature records such as the length parameter behind linked dimensions.

`ReadNativeLink` now reads the manager stream before the configuration stream, because the manager decides whether the saved path applies. A part that fails in both streams therefore reports the manager error first.

The packed display guard admits `moDisplayDim_c` only for one binary64 value in the `data` field. A face reference in a configuration is read only in an ordinary part.

Every record is admitted only on the saved source path at schema 1. `ReadConfigMut` keeps the old configuration tables unless its caller asks for the saved ones. The writer has no new support.

## Evidence

Decoded values were compared with separate native measurements of the same saves:

| Recipe | Saves | Values compared | Agree |
| --- | ---: | ---: | ---: |
| `ref-axis` | 3 | 216 | 216 |
| `ref-csys` | 3 | 246 | 246 |
| `ref-plane-three-points` | 3 | 240 | 240 |
| `ref-point` | 3 | 189 | 189 |
| `ref-mate-reference` | 3 | 195 | 192 |
| `plane-perpendicular` | 3 | 246 | 243 |
| `dim-linked` | 8 | 480 | 477 |

The nine disagreements are three repeated patterns:

- `ref-mate-reference`: the decoded face belongs to the seed feature. SOLIDWORKS reports no parent for the folder.
- `plane-perpendicular`: the file also holds the driving value of the reference point. The SOLIDWORKS binding list omits it, but its feature tree has it and agrees.
- `dim-linked`: the displayed copy of one length is one unit in the last place low. See [the linked dimension gotcha](../../../../Gotchas/Solidworks/Archive/LinkedDimensionValues.md).

This revision was compared with base `218701b09e` on 797 retained saves. The counts include [saved sketch holes](SavedHoleRecords.md).

| Measure | Base | With holes | This change |
| --- | ---: | ---: | ---: |
| Saves whose typed walk completes | 226 | 262 | 288 |
| Saves that completed before and now stop | | 0 | 0 |
| Saves whose public document changed | | 0 | 0 |

## Limits

All 797 saves are exposed training evidence. This is not held-out validation, native acceptance or writer support. A completed walk means that every byte of the stream has an owner. It does not mean that the feature is available in the public document, which is unchanged.

The reference recipes cover one rectangular blind extrusion on the Front Plane. Their saves are nearly identical, so they show repeatability and not generality.

These values are read but no measurement confirms them: the six mate slot numbers, two plane numbers, two coordinate system numbers and the dimension status marks. Fields with neutral names such as `f98` or `slot0` have no known meaning.
