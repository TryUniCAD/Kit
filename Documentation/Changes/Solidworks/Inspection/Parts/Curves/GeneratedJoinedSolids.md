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

## Accepted offline delivery

[Scoped approval](https://github.com/TryUniCAD/Kit/pull/1022#pullrequestreview-6588321255) covered excerpts at `7302324d1508d55de2d42e137b1e4c6cdea53d6f`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53255324328) passed at `8003be1ec9f402eeefdad8566120e729de18196b`. The accepted [main revision](https://github.com/TryUniCAD/Kit/commit/8003be1ec9f402eeefdad8566120e729de18196b) is `8003be1ec9f402eeefdad8566120e729de18196b`.

Seven joined SDK cases and the isolated wheel import check passed across eight Linux shards. All eight native file compatibility shards passed. The candidate repaired both the partial read failures on c184902494cb84802e8fef4bbe92486937693d2c and eager writer import on 44e4807739d405319e14242a54f47a03b378b606. No new SOLIDWORKS session, publication or catalogue qualification.

Linux call records for this scope (8 passed) · [TestReport-12](https://github.com/TryUniCAD/Kit/actions/runs/53255324328/artifacts/18448432078) · [TestReport-20](https://github.com/TryUniCAD/Kit/actions/runs/53255324328/artifacts/18448765974) · [TestReport-25](https://github.com/TryUniCAD/Kit/actions/runs/53255324328/artifacts/18448621872) · [TestReport-28](https://github.com/TryUniCAD/Kit/actions/runs/53255324328/artifacts/18448471785) · [TestReport-30](https://github.com/TryUniCAD/Kit/actions/runs/53255324328/artifacts/18448163050) · [TestReport-36](https://github.com/TryUniCAD/Kit/actions/runs/53255324328/artifacts/18448143219) · [TestReport-44](https://github.com/TryUniCAD/Kit/actions/runs/53255324328/artifacts/18448252202) · [TestReport-45](https://github.com/TryUniCAD/Kit/actions/runs/53255324328/artifacts/18449125197)
