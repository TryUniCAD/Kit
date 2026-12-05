# Faithful selected-seed projection contract

This is a research implementation contract, not a production support declaration. The native seed, graph and body evidence cover exactly the 18 SHA-pinned archives in `InputScope.json`. Every file has been inspected, so none is a reserved holdout for this proposed reader. Whole-feature semantics, native-written output acceptance and same-family holdouts remain open.

## Exact observed seed scope

Sixteen rectangular-seed archives have five distinct points, four shared-endpoint lines, one coincidence and two driving linear dimensions. The points form four corners plus a separate fixed sketch origin. The lower-left corner equals the origin in position but remains a different, nonfixed entity. Only the explicit coincidence anchors those two points. The four sides are axis aligned in their saved geometry. There are no horizontal or vertical constraint records.

The native API reports these sketches underconstrained. All four saved lines and all four nonorigin points have `isFullyConstrained = false`. Preserve these flags independently from solver status. In the two circular-seed archives, the API reports a fully constrained sketch while `CircArc3D.isFullyConstrained` is false. The saved fixed centre and diameter driver are distinct evidence; individual entity flags cannot substitute for native sketch solver acceptance.

The linear dimensions measure the bottom side in X and the right side in Y. The Y dimension does not have the origin-anchored corner as an operand. The common-settings observer ranks are `(4,5)` or `(2,3)` across the paired files; the operand observers are consistently start rank 1 and end rank 0. No object ID or parameter name is a general rule: the report retains them only as source identities.

## Production integration boundary

Keep these existing paths unchanged:

- `Rectangle/ReadRectRules.py`: the qualified five-rule and two-dimension family retains its exact gate
- `Rectangle/ReadRectAxes.py`: no axis relation is synthesized from geometry
- `Rectangle/ReadRectDim.py`, `CheckDimCache.py`, `CheckDimFrame.py`: their shared-anchor and axis-placement assumptions remain scoped to their existing family
- `Graph/SelectExtrusion.py`: its whole-document two-feature contract remains strict
- `Projection/ProjectPrism.py`: it must not discard the final operation or substitute a seed cuboid for the final body

The existing broad semantic path already produces the exact source relations:

```text
DocumentRead.ReadFusionDoc
  → ProjectFusDoc
  → SketchProjection.ProjectSketches
  → SketchRules.AttachRules
      → GeomRuleProjection.BuildGeomRules → GeomRuleAttach.AttachGeomRule
      → DimRuleProjection.ProjectDimRules → DimAttach.AttachDimRule
  → SketchQualification.QualifySketches
```

Reuse this selected-sketch result. Do not add a duplicate `SeedSketch` reader. The 18-archive SDK comparison proves that the broad reader preserves every seed entity, exact coincidence operands, both actual right/bottom-side dimensional operands, model-parameter identities and values, driving states, and no fabricated axis relations. It performs reciprocal source membership checks and leaves the parent document's unresolved operations explicit. `fusion.geometry_partial = false` qualifies this sketch's complete geometry and relation roster; it does not qualify every feature or whole-document conversion.

The production repair is confined to `src/convert/Formats/Fusion/Sketches/SketchPrimitive.py`:

- map the saved native origin point to construction/helper geometry, retaining its fixed state and source identity
- preserve the existing typed `Point3D.isFullyConstrained` and supported curve constraint flag in `fusion.native_is_fully_constrained`
- reject a point flag outside the binary Boolean domain instead of coercing an invalid byte to `true`
- retain the existing curve layout and admission guards unchanged; no new fully constrained curve layout is admitted here

A whole sketch's native solver status remains separate. It cannot be computed by AND-ing the saved entity flags and must not be copied from research truth into production output. The broad reader's whole-document partial diagnostics and retained source payload remain explicit. A complete selected-operation dispatcher may reuse the verified seed subcomponent only while independently proving every other feature, body, scope and history gate.

### Neutral rectangle result

The selected sketch must contain exactly the observed entities: five points and four lines. The origin point is fixed and construction geometry. The four actual corner points and four lines remain nonfixed. Their geometry comes from saved typed coordinates in centimetres, converted to millimetres. Retain native `isFullyConstrained`, projection/reference flags, native normal and provenance in attributes without adding constraints.

Emit exactly three `SketchRelation` values:

1. `coincident`, with the saved corner and distinct origin point references, from the one saved coincidence record
2. `distance_x`, with the saved bottom-side ordered point references, `driving = true`, and the corresponding verified model-parameter ID
3. `distance_y`, with the saved right-side ordered point references, `driving = true`, and its corresponding verified model-parameter ID

Keep the closed profile as the actual four-line identity loop. Do not add four axis constraints, endpoint coincidences for already shared points, a corner fixation, or a full-constraint claim. Preserve partial constraint state explicitly. For the circular seed, preserve its actual two points, one circle, fixed centre and one driving diameter dimension through a separately scoped exact reader; do not make a four-line reader accept a circle.

### Ownership and dimension guards

- Resolve only the selected sketch's `children`, `constraints`, and `dimensions`; require their union to account for every selected child and rule. Separately inventory the whole document in the parent dispatcher, including other feature sketches.
- Require each selected point, line and dimension to return to the same sketch through parent fields. A geometric coincidence must bind the actual distinct origin and actual corner with the correct flags and observer frame.
- Follow `FusionSketchLinearDim.dcParameter → DcDoubleParameter.parameter → Parameter`; require reciprocal parameter and owner links, active/noneliminated status, actual driving status, finite values, units, dynamic update ownership and table/index membership. Parent work owns generalized parameter-table verification. Model parameters remain model parameters after naming.
- Check X/Y orientation against the saved constraint code and actual point coordinates. The dimension's ordered endpoints must form exactly one selected line. The Y side may lie at a nonzero X coordinate. Do not apply the old reader's origin-on-both-dimensions assumption.
- Verify nested `LinearDimensionInfo` value, endpoints, annotation plane, extension geometry, driven flag, expression and reference positions against the selected operands and parameter, retaining unmodeled presentation data as an explicit qualification boundary.
- Verify common-settings and operand observers. Accept only independently established observer variants; `(2,3)` and `(4,5)` are observed here, not a claim that arbitrary ranks are valid.
- Require a coherent native curve-normal convention and preserve its sign. `ReadLine` can be used with the observed normal. Do not replace saved negative Z with the legacy constrained-rectangle default positive Z or infer extrusion direction from it.
- Refuse projection if any selected rule or parameter has no faithful neutral owner, even if the body geometry looks correct.

## Final geometry integration

The existing typed journal machinery already reads the final planar geometry for eleven archives:

```text
ReadPlanarState(history, history.Stream.CurrentStateId)
  → MakeLiveTable / Materialize / alias validation
  → ReadPlacedBody
  → BuildPlanarBody
```

This path retains live-version state and alias resolution, body/lump/shell ownership, single owned outer loops for each planar face, coedge use, straight-edge carrier checks, planar face equations, outward convex rings, Euler characteristic and positive finite volume. `MapPlanarBody` applies body transformations and corrects reflected ring orientation. Do not bypass these guards or request an earlier seed state merely because it is easier to decode.

A dedicated `Native/Geometry/ProjectPlanar.py` can map the verified final `PlanarShell` objects to existing neutral `BrepModel` records. Construct exact vertices, straight curves, directed edges/coedges, planar loops/faces, shells and bodies from the recovered references and rings. Keep shared edge identities and face orientation. Preserve typed source identity/provenance. Validate the resulting neutral Brep topology through the existing `BrepModel` validator. Do not call `BuildPrism` on the seed to represent a chamfer, movement, scale, mirror or face offset.

The research command independently integrates signed face triangles for volume and first moments. These values, aggregate centre, bounds and each body's vertex/edge/face counts match native API measurements for all eleven planar files. No native mass-cache values enter the calculation. The native API comparison is separate from the independent written-recipe analytic expectations.

Snapshot consistency, ownership of the final journal by the current design body/feature, graphics/material/scene scopes, complete feature selections and live parameter history remain mandatory integration gates. This command inventories snapshot entity types; it does not yet prove correspondence of the final snapshot solid with the journal. Keep failures explicit.

The seven remaining curved archives are correctly refused by the current planar reader at the multiple-loop face guard. Their holes and circular bosses require multiple loops and curved surfaces/edges. Extending the planar reader by skipping loops or treating a cylinder as a plane would produce incorrect geometry. Add a separately verified curved-topology projection only after the actual loop, trim and surface records are understood.

## Evidence counts

`Evidence/Inspection.json` contains 334 independent native/typed seed comparisons and 866 complete SDK seed-fragment comparisons across 18 real archives. Eleven final planar geometries match body count, independently integrated volume and centre, aggregate bounds, and per-body volume/bounds/vertex/edge/face counts. The remaining seven are refused. `Evidence/SourcePins.json` records every Python source hash during the process. Complete decoding and native output acceptance remain false.
