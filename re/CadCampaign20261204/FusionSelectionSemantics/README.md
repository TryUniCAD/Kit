# Fusion input selection topology correlation

Status: five input selections mapped and independently compared. Complete features, neutral projection, writer support, held-out selection variants, and native generated conversion acceptance remain unqualified. No production source, planning state, CAD runtime, commit, or PR changed in this bounded child.

Owner: `/root/sw_semantic_correlate`, under the campaign root's existing assignment. Scope: the two offset archives and three two-distance chamfer archives already captured in `FusionNative/Inputs`. The root retains the parent scope and planning synchronization.

## Result

| Scope                | Files | Owned input state                                              | Physical selection                                                                               | Native agreement                                                                                                                         |
| -------------------- | ----: | -------------------------------------------------------------- | ------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------- |
| Offset face          |     2 | Seed extrusion ends at 21; offset starts at 21 and ends at 26  | Recipe tag `2`, operation `301`, secondary `0`, approach `0`; face slot 27, saved record 102     | Plane normal +Z; stored and API origins both [20, 10, 10] mm; API point lies on the plane and inside its independently decoded perimeter |
| Two-distance chamfer |     3 | Seed extrusion ends at 13; chamfer starts at 13 and ends at 14 | Adjacent face tags `5`, `6`; endpoint triples (`6`, `5`, `1`) and (`6`, `2`, `5`); edge slot 122 | Unordered endpoints [40, 20, 0] and [40, 20, 10] mm; local flip true and local tangent chain false                                       |

These IDs and values are observations. The resolver does not contain them as selection constants. All five repeat parses are identical. Forty-one explicitly named scalar or predicate comparisons agree with the independent native observations. Fifty contradictions injected after complete real archive parsing are refused. Four fresh CLI process checks pass: the pinned repeat accepts; changed source pins, native truth, and input bytes refuse before publishing an output directory.

`isTangentPropagation` on the chamfer feature is not substituted for `DcChamferData.bIsComputeChain`. The native endpoints are compared as an unordered pair. This receipt does not establish ordered distance-leg interpretation from `bflip`.

## Resolution contract

1. Follow `targetDataRefs` → `ModelDataRef.dataRefs` → `BrepRef`. Require one local, active operand, its feature parent and membership in the feature's children. Assembly occurrence references and reversed/recompute branches remain unsupported.
2. Bind `rScope` to the input asset, segment, actual `FusionComponent.persistentId`, and component scope type 2. Resolve `refBodies` to `DcBody`, its persistent `Body`, owning fragment, component body containers, and reciprocal references.
3. Bind the `BRepHistorySerializer.partName` to the actual archived history. Resolve `mapBodyId` against the live body's entity tag, rather than a slot number or assumed first body. Require the selected body's seed extrusion end to equal the modifying feature start.
4. Materialize that exact journal state through the existing alias and revision validators. Validate the complete closed planar body with `BuildPlanarBody`: reciprocal body/lump/shell/face ownership, loops, partners, edges, vertex owners, plane incidence, convex ring orientation, Euler characteristic, and positive volume. Both reconstructed seeds measure 8 cm³ from topology; no mass cache is used.
5. Follow the actual owner attribute chain, checking canonical owner aliases, reciprocal sibling links, and one generic tag per face/body. Bind the body operation tag through reciprocal feature-ID maps to its seed and through the seed's body progenitor UUID/secondary tag. Preserve the observed body secondary identifier 7.
6. Translate the recipe's ASCII primary bytes into the corresponding complete topology tag `(primary, operations, secondary, approach)`. Require each indexed tag to name exactly one face of that selected body in that state, with no duplicate or unused operands.
7. Resolve an adjacency edge by the actual two face owners plus the actual endpoint face triples. Validate the offset recipe's four distinct edges against the complete selected face perimeter. No coordinate comparison, topology-cache index, body mass, or authoring ledger chooses the selection.
8. Only after selection is fixed, compare the selected geometry with the API. Preserve the saved and API plane origins independently. Plane equivalence uses normal and incidence, not origin-coordinate fitting. The API origin also lies inside the measured selected face in this corpus.

The narrow research resolver refuses lightweight tags, composite tag groups, nested generic tags, placed bodies, non-planar selected bodies, unconsumed tags, ambiguous topology, noncanonical recipes, and other branches. Those remain explicit unresolved domains, even where the general codec preserves their typed bytes.

## Reproduction

Use the campaign's frozen reader source because concurrent SDK work can change imports. The accepted source closure contains 2,659 imported Python and applicable Fusion format-data files. Source bytes, native truth, all five inputs, and all three research tools are pinned before use and checked again before publication. The repository revision is context only; it is not asserted equivalent to the frozen reader.

```sh
.venv/bin/python re/CadCampaign20261204/FusionSelectionSemantics/Verify.py \
  --reader-root /private/tmp/KitFusionSemanticFrozenSource20261204 \
  --pins re/CadCampaign20261204/FusionSelectionSemantics/Evidence/SourcePins.json \
  --output /private/tmp/UnusedFusionSelectionEvidence

.venv/bin/python re/CadCampaign20261204/FusionSelectionSemantics/ProcessChecks.py \
  --reader-root /private/tmp/KitFusionSemanticFrozenSource20261204 \
  --pins re/CadCampaign20261204/FusionSelectionSemantics/Evidence/SourcePins.json \
  --output /private/tmp/UnusedFusionSelectionProcesses
```

[Report](Evidence/Report.json) SHA-256: `5bc39a31b83578e50cd1a9fc29f9e09483e0fd8d3e1e1248341c859906654b5b`.

[Source and data pins](Evidence/SourcePins.json) SHA-256: `6783513b3e3e64d09901ecaccb2ce73057a34e9c4f7a3e55eb43df3e76b06c4f`.

[Process checks](Evidence/ProcessChecks.json) SHA-256: `1a394fd7e83fcf4c96494919a7d8908bc9a962f993c65417694b6fef3811a8fb`.

## Existing authority and next boundary

The tag interpretation corroborates the earlier [offset correlation](../../Fusion/Reconstruction/FaceOffsets/Findings.md). This campaign additionally checks reciprocal ownership, complete bounded perimeter, explicit adjacency endpoints, revision aliases, and the five campaign API selections. Typed source authority is `EntityCodec/Recipes/ReadTagsMut.py`, `Recipes/Model/*`, `Journal/Reading/Attributes/ReadTagGroups.py`, `Sketches/FaceSupport/FaceRecipes.py`, `Native/SignedPrism/CheckSignedOwners.py`, and `Journal/Planar/BuildPlanarBody.py`. Their exact bytes and dependencies are in the source receipt. No new Fusion binary analysis was performed.

A production follow-up needs a separately reviewed bounded input-selection model and resolver under `src/convert/adapters/Fusion/Native`, shared by modifying feature projections. Port the proven ownership and incidence contracts with named topology operands. Do not copy observed labels, slots, saved values, or records into production. Keep complete source custody, unknown/refusal behavior, and unqualified read metadata. General topology, nested tags, multiple bodies/targets, placement, ordered chamfer leg orientation, feature projection, writing, held-out qualification, and native converted-output acceptance remain open. No production paths are claimed by this research delivery.
