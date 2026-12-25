# Saved sketch holes

The saved ResolvedFeatures reader now follows the records of a simple sketch hole:

- the `moSketchHole` feature, which uses the extrusion layout and dispatch
- `moCompSolidBody_c` body members and the object array behind the `has_f548` branch of `moAtomFeature_c`
- `moSingleFaceRef_w` and `moCompFace_c` face references
- the `moEndFace3IntSurfIdRep_c` and `moFromSktEnt3IntSurfIdRep_c` face identities
- the horizontal and vertical point distances `sgPntPntHorDist` and `sgPntPntVertDist`

An offset plane reference may now name a face as well as a plane. Any other class is still refused. See [the plane or face gotcha](../../../../Gotchas/Solidworks/Archive/PlaneReferencesNameFaces.md).

Every record is admitted only on the saved source path at schema 1. The cold path keeps its existing refusals. The writer has no new support.

## Evidence

The layouts were compared with separate native measurements of the same saves. In all 26 hole saves the hole diameter, profile centre, seed face, body member, chooser faces and end condition agree. In each save, eight single changes to the decoded or measured values were tried, and all 208 were refused.

The two point distances were also compared in 10 `sketch-point` saves. 460 of 480 values agree. The other 20 are one pattern, described in [the origin identity gotcha](../../../../Gotchas/Solidworks/Archive/OriginAttachmentIdentity.md).

This revision was compared with base `218701b09e` on 797 retained saves:

| Measure | Base | This change |
| --- | ---: | ---: |
| Saves whose typed walk completes | 226 | 262 |
| Saves that completed before and now stop | | 0 |
| Saves whose public document changed | | 0 |

The 36 added saves are `hole-simple` (10), `hole-depth-qualification` (6), `hole-support-qualification` (10) and `sketch-point` (10).

## Limits

All 797 saves are exposed training evidence. This is not held-out validation, native acceptance or writer support. A completed walk means that every byte of the stream has an owner. It does not mean that the hole is available in the public document, which is unchanged.

The evidence covers blind and through simple holes on the end face of one rectangular extrusion. It does not cover counterbores, countersinks, threads, draft, reversed holes or holes that affect several bodies. A face reference with a kernel surface branch is still refused.
