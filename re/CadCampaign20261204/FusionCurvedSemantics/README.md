# Decode axial curved body geometry

`DecodeAxial.py` reads the current native journal state of seven committed hole and pattern archives. It traverses every owned body, lump, shell, face, loop, coedge, edge and vertex. The supported geometric domain is one unplaced solid bounded by planar faces and complete Z-axis circular cylinders. Mixed arc/line trims, partial circles, noncircular ellipses, cones, other surface types and arbitrary placements refuse.

```sh
.venv/bin/python re/CadCampaign20261204/FusionCurvedSemantics/DecodeAxial.py --output /tmp/KitFusionAxialNew
```

`--root` selects the checkout containing the exact CAD inputs. `--reader-root` optionally selects an immutable authored-source snapshot containing `src/`; it does not select different input data. The command records and checks imported modules, JSON and compressed Fusion vocabularies, tool and manifest bytes, source revision and every input SHA. Outputs require an unused external directory. The frozen-source path supports parallel research without changing the source under an active verification process.

The decoder preserves all trim loops. It checks loop and coedge ownership, reciprocal next/prior and partner links, shared endpoints, two uses per edge, curve-to-vertex geometry, face winding, surface incidence and complete current topology census. Full circular edges retain their actual single periodic vertex. The Euler calculation uses each face's loop count, rather than treating an annular face as a disk.

For this bounded axial domain, every nonhorizontal boundary has zero Z normal. The divergence theorem therefore gives the volume and first moments from the actual oriented horizontal cap regions:

```text
volume = sum(z * signed_cap_area)
first_moment_x = sum(z * signed_cap_first_moment_x)
first_moment_y = sum(z * signed_cap_first_moment_y)
first_moment_z = sum(z² * signed_cap_area / 2)
```

Polygon regions use their exact ordered straight-edge endpoints. Complete circles use their saved centres, major-axis radii, normal, parameter interval and edge/coedge senses. Inner-loop signs subtract holes. Surface area includes the actual trimmed planar regions and each cylinder's saved radius and cap-to-cap height. Bounds include circular extrema, not just periodic vertices. No body mass-cache value or authoring ledger enters these calculations.

## Native comparisons

All seven files pass body count, independently integrated volume, surface area, centre, bounds and native vertex/edge/face counts: 56 comparison groups. Every file repeat-decodes identically.

| Archive                      | Vertices | Edges | Faces | Loops | Genus |
| ---------------------------- | -------: | ----: | ----: | ----: | ----: |
| Hole baseline and both edits |       10 |    14 |     8 |    10 |     0 |
| Circular pattern baseline    |       10 |    10 |     7 |    20 |     4 |
| Circular pattern count edit  |        8 |     8 |     6 |    16 |     3 |
| Linear pattern baseline      |       12 |    16 |    10 |    14 |     0 |
| Linear pattern count edit    |       14 |    18 |    12 |    18 |     0 |

[Evidence/AxialReport.json](Evidence/AxialReport.json) retains the source graphs, measures, independent native observations and complete reader/data pins. [Evidence/ProcessChecks.json](Evidence/ProcessChecks.json) records actual command processes: seven-file success, incorrect native surface area refusal and incorrect input hash refusal. Failed comparisons publish no output directory.

The native observations come from the already source-pinned campaign captures identified in `InputScope.json`. They are comparison targets; they do not supply the decoded geometry. No new CAD process was launched.

## Explicit unfinished knowledge

The two linear-pattern files contain periodic vertex-owner index `2`; their closed-circle owner has identical start/end vertex identities and the stored point lies on the exact parameterized carrier. The research reader retains this raw code under `unqualified_vertex_owner_indices`. Its complete legal domain and the save condition choosing it over observed index `0` remain unknown. The production planar vertex reader remains unchanged.

This verifies the recorded body geometry, not complete feature semantics. Current-operation ownership, snapshot correspondence, complete face/edge selection semantics, native code domains, same-family heldouts, generative writing and native conversion acceptance remain open. No opaque loop is skipped, production admission weakened, or board feature marked complete.
