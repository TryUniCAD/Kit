# SOLIDWORKS cut history semantics

Status: a bounded first-body operation repair, verified against 66 admitted native P04 archives from six cases. Complete feature decoding, broader legal record domains, writing, same-family held-out qualification, and native converted-output acceptance remain unfinished. No CAD application or API ran during this task. No private native archive is published.

Owner: `/root/sw_semantic_correlate`, under the campaign root's live assignment. The root owns planning, native resources, commits, and delivery. These six cases remain part of the existing campaign; this child does not change their native project status.

## Result

The accepted `a7cf9be554b10c9ceb6d42e7b9f44c0308c6671d` reader and the repaired reader use the same complete corpus and verification tool. The baseline has 2,550 agreements and 66 mismatches, all the first `BlindBoss` being reported as `join`. The repaired reader has 2,616 agreements and zero mismatches.

| Evidence                                                                                |                 Coverage | Result                                                                                                                           |
| --------------------------------------------------------------------------------------- | -----------------------: | -------------------------------------------------------------------------------------------------------------------------------- |
| Complete configuration → resolved history → stream-end proof                            |              66 archives | Earlier boss, distinct transfers, cap, target body, cut profile, final cut and final body agree                                  |
| Live D1 dimensions, exact raw SI values and public driving ownership                    |               126 owners | Both features in blind cuts; only the earlier boss has a depth in the six through-all variants                                   |
| Native API sketch frames and physical extrusion direction                               |       132 feature states | XY and YZ, baseline pairs, dimension edits, inch units and through-all variants agree                                            |
| Full linked public SDK B-rep                                                            |                66 bodies | Volume and centroid agree with independent native measurements; B-rep validates and links to the final design body               |
| Independent stock/tool prisms from the two live profiles and extents                    |           66 differences | Subtracted geometric volume and first moments agree with native measurements; all 12 directed result rings match the saved solid |
| Public archive compatibility, sketch dimensions and preserved writer/refusal boundaries |                52 checks | Pass                                                                                                                             |
| New archive-level contradictory source order, body owner and profile dependency         | 3 checks, included above | Complete proof refuses; no creator is invented                                                                                   |
| Complete 66-file pinned CLI repeat and three fresh integrity contradictions             |              4 processes | Repeat passes; changed reader pins, native truth or bundle refuse before output publication                                      |

All 66 public full reads repeat deterministically. Each still retains 26 native-only feature definitions. The attestation/read-status metadata keys recorded by this verifier are absent; no flags are added, removed, or promoted. The number of fully decoded campaign features remains zero.

The existing native P04 reports do **not** contain direct body bounds. This task records that gap. Bounds are separately compared with the stock bounds derived from independent API sketch endpoints, sketch frame and boss depth. These are not described as measured body bounding boxes.

## Production behavior

`Core/Cut/CutBaseBoss.py` uses the existing complete `CutProof`. It requires exactly two source-ordered operations, matching source IDs, names, operation families, profile dependencies, native stream, boss record/end ownership, distinct transfer identities, selected boss body and complete stream closure. Only then does `AttachCutOp` mark the earlier boss as `creates_base_body=True`. Unknown or contradictory histories retain their previous unqualified source representation. No archive grammar, end-condition domain or default is relaxed.

`Core/Cut/FaceProjection.py::FindCutBoss` accepts the actual earlier active extrusion as either `create` or `join`. Its unique identity, earlier ordering, unsuppressed state and complete cut-source proof still apply. This keeps the historical face selection and cut frame when the first body is correctly named `create`. A temporary label-only repair exposed this guard and was not retained as accepted evidence.

The native opcode and family fields remain unchanged. The final feature remains `cut`, selects the same earlier boss body and retains the same live D1. No geometry cache or writer behavior is changed.

## Direction convention

`moEndSpec_c.getDirection()` is the stored reverse flag. In this corpus it agrees exactly with the API's `reverse_direction=False` for both features. That does not make the neutral flags identical. A positive boss goes along its actual sketch normal. A cut with that API flag goes inward, against the selected face-sketch normal. Thus the cut's neutral `direction` is the frame normal and `reversed=True`; its physical vector is the negative normal.

The verifier reconstructs each native sketch frame from the independent API model-to-sketch transform and compares the world physical vectors. It also checks the actual cut result rings. No direct comparison between API reverse and neutral `reversed` is used as the semantic rule. Additional direction, face, draft and scope branches remain unqualified.

## Record authority and geometry derivation

[Recorded loader knowledge](../../solidworks/records/Serialize.md), sections 0, 1, 4 and 5, establishes archive references, `moEndSpec_c` field ownership, the shared `moExtrusion_c`/`moICE_c` serializer, and the live `moLengthParameter_c` value in metres. In particular, the extrusion serializer has no independent boss/cut operation word. This repair uses complete history and body ownership, not a guessed scalar operation flag. No new vendor binary inspection was performed.

The existing `ReadCutConfig`, `ReadCutLinks` and `ReadCutProof` cursor grammar binds the first profile/boss, cap support and second profile/cut, then reaches the exact resolved-stream end. `ReadCutSolid` identifies the earlier boss as target owner. `ReadBossDepth` supplies the actual owner-linked display dimension; the verifier reads its exact eight bytes and compares the API's independent SI value and public driving parameter.

The geometry verifier calls existing `BuildPrism` for the live stock and cut profiles in their actual public support frames. `ReadPartMass` integrates those generated shells. Subtracting their signed volume and first moments predicts the cut solid's mass. The complete directed boundary is the stock rings plus reversed tool rings, with coincident cap rings becoming hole boundaries. Every expected ring matches exactly one saved directed ring. This is a geometric difference proof for these admitted rectangular pockets and through holes; it is not a new general boolean B-rep implementation. No mass cache, per-case lookup, fitted coordinate, donor block or authoring ledger supplies a result.

## Reproduction and custody

The frozen final reader is `/private/tmp/KitSwCutFinalReader20261204`: an authored-source `git archive` of `a7cf9be554b10c9ceb6d42e7b9f44c0308c6671d` with the three reviewed production files applied. `SourceCustody.json` records its base, archive digest and exact patch hashes. The report pins 3,724 imported source and applicable format-data files. Concurrent Fusion edits are excluded by using this frozen checkout, not by omitting imported dependencies.

The native capture remains at revision `c002199a9bd492c77eb3392940468f92bf7cc7a4`. The six bundle hashes, 66 member hashes, healthy controls, raw native report and independent verification receipt are checked. The filtered truth is compared back to the original raw API observations. Old capture and decode reports remain immutable.

```sh
.venv/bin/python re/CadCampaign20261204/SolidWorksCutSemantics/Verify.py \
  --reader-root /private/tmp/KitSwCutFinalReader20261204 \
  --evidence-root /private/tmp/KitSwResume20261204 \
  --pins re/CadCampaign20261204/SolidWorksCutSemantics/Evidence/SourcePins.json \
  --output /private/tmp/UnusedSolidWorksCutVerification

.venv/bin/python re/CadCampaign20261204/SolidWorksCutSemantics/ProcessChecks.py \
  --reader-root /private/tmp/KitSwCutFinalReader20261204 \
  --evidence-root /private/tmp/KitSwResume20261204 \
  --pins re/CadCampaign20261204/SolidWorksCutSemantics/Evidence/SourcePins.json \
  --output /private/tmp/UnusedSolidWorksCutProcesses
```

[Baseline report](Evidence/BaselineReport.json): `02f64a2847844cd837b2ed096d888f31ad84d8b9a096b4a20d0c6eecbcee5e23`.

[Repaired report](Evidence/RepairedReport.json): `dd8b322263d86aa989c7c980022437ffd0a51a6f903966abb7aaf4b3dcd90b74`.

[CLI process checks](Evidence/ProcessChecks.json): `47a50d0b45cb19455ebb1a5c67f9e8172b9f20ba057dffec5cc6c5ec0f7677d7`.

The source/data receipt, local checks and artifact index bind every owned path. Production, process and archive changes are ready for root review. No commit, PR, push, native job or project completion is claimed by this child.
