# Read a plate with a raised rectangular boss

`B08-JoinedSolids` covers the [generated joined part](../../../Construction/StandaloneJoinedBoss.md). Both rectangular sketches lie on the same Front plane. The second extrusion joins the first one and leaves one body.

## Use

Call `convert.open_document(path)` for the full read or pass `include_brep=False` for the design alone. When passing bytes, specify `source_format="solidworks.sldprt"`. Each mode returns the two ordered sketches with horizontal and vertical relations, two independent D1 parameters in metres, two extrusion steps and the final body. Identify the depth by its feature owner. The second value is the height above the Front plane, including the plate thickness.

The reader checks the shared support, [axis relations](../../../../../Gotchas/Conversion/Solidworks/Readers/StockBodies/JoinedProfileAxisRelations.md), dimension owners, configuration, creation history and consumed stock. It prepares a fresh candidate from the recovered design and requires equality of all ten uncompressed streams in order. A recognized join that fails this comparison raises a format error in strict mode. With `strict=False`, the result carries `sldprt.joined_unresolved` and [native feature identities](../../../../../Gotchas/Conversion/Solidworks/Readers/StockBodies/UnresolvedJoinHistory.md) without editable definitions, parameters or bodies.

The full read builds a closed shell in millimetres. The plate's top face has an inner loop at the foot of the raised walls. Only the material above the plate adds volume. The raised roof replaces the same area removed from the ledge. Read volume and surface area from the body's topology summary and the three centroid coordinates from `solidworks.body_centroid_mm` in its attributes. There is no raw Parasolid partition to extract.

## Evidence

Windows SDK bde48c7a8f0501ecd9c9f4311a27bcea38e83aa1 recovered two independent metre depths and both constrained rectangles through 32 JSON exports from 16 archives by 64fc911338b1dd0e623a5a709b1aa135b27bcfe8. Both Python runtimes returned one 11-face solid per full read. Maximum absolute differences against the inputs were 5.83e-11 mm³ or less in volume, zero in area and 2.85e-14 mm or less per centroid coordinate. Shared candidate execution is pending. No new SOLIDWORKS session, pattern or native qualification.

The [Python 3.13 report](../../../../../../re/solidworks/measurements/2026/GeneratedJoinedSolidsClassic01.json) and [Python 3.14 report](../../../../../../re/solidworks/measurements/2026/GeneratedJoinedSolidsModern01.json) link each design and full JSON digest to the corresponding [classic](../../../../../../re/solidworks/measurements/2026/JoinedBossClassic01.json) or [modern](../../../../../../re/solidworks/measurements/2026/JoinedBossModern01.json) archive digest. All eight designs per runtime retained the exact two native depths, four axis relations per sketch and the join dependency with no diagnostics. Each full read contained 16 vertices, 24 edges, 48 coedges, 12 loops and 11 faces. Independent calculations used the original bounds and the difference between the two blind depths.

The [shared suite](../../../../../../tests/Convert/Solidworks/JoinedSolids) covers both projections, mixed length units, signed volume from the trimmed shell, raw extraction refusal and an inconsistent keyword stream. This scope excludes saved partitions, patterns, general booleans, published writing and application lifecycle acceptance.
