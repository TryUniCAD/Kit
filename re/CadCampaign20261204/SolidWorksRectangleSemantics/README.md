# Standalone SOLIDWORKS rectangle semantics

Status: a bounded body-roster repair with 12-file native semantic comparison. Full feature decoding, all source record domains, writing and native generated-output acceptance remain unqualified. Zero bodies is the correct source result for these standalone sketches; no CAD output was generated or accepted.

Task: `CadCampaignSolidWorksRectangleSemantics`. Owner: `/root/sw_semantic_correlate`, under the campaign root's live assignment. The root owns planning, native resources, commits and delivery. The two existing P01 cases remain in progress.

## Evidence

The accepted source baseline is `448a1ee69` at its full revision recorded in the source receipt. The same final verifier reports 668 agreements and 16 mismatches: eight archives expose a synthetic body in both full and design-only reads. The repaired reader reports 684 agreements, zero mismatches and zero bodies in all 12 archives.

| Subject                                                               |                      Scope | Result                                                                                                                                      |
| --------------------------------------------------------------------- | -------------------------: | ------------------------------------------------------------------------------------------------------------------------------------------- |
| Public full/design-only sketch, parameter, support and feature intent |                   12 pairs | Identical semantic projections                                                                                                              |
| Independent repeat full read                                          |                12 archives | Identical neutral serialization                                                                                                             |
| Exact source SI scalar and live driving owner                         | 24 width/height parameters | Matches native API values, public millimetres and feature/sketch membership                                                                 |
| Saved constraints and actual ordered operands                         |                   84 rules | Seven per sketch bijectively match the native relations; four inferred loop seams are kept separate                                         |
| Physical line geometry                                                |                   48 lines | Matches native segment identities and world endpoints                                                                                       |
| Principal frame, display units, section area and centre               |                12 sketches | Matches API frames and measurements, including YZ, inch units and independent dimension edits                                               |
| Fully defined source state                                            |                12 sketches | API reports fully defined; analytic Jacobian of the actual constraints and source-proved loop joins has rank 16 for 16 endpoint coordinates |
| Public compatibility and actual archive contradictions                |                  72 checks | Pass, including actual solids, extra history and an unrecognized modeling owner in both read modes                                          |
| Pinned complete 12-file CLI repeat and integrity refusals             |                4 processes | Repeat passes; changed source pins, native truth and bundle bytes refuse before publication                                                 |

The neutral `Sketch` model has no `fully_defined` field. The raw API state and independently derived rank remain separate research evidence. No placeholder constraint or new public state field is invented. The native body-free measurements have `volume_mm3=None`; that is not treated as a failed zero-volume solid.

## Cause and repair

The closed `ReadRectPart` result already proves no configuration atoms, no region groups and an exactly terminated single-sketch resolved history. The former body decision additionally required one exact empty-partition fingerprint. Its delta byte 45 is 2 in baseline A/YZ and 3 in the repeated save, dimension edits and inch source. The rest of the two partition bodies is unchanged. The byte's meaning remains unresolved. Production does not read it differently or widen its accepted values. The [twelve-file saved-state comparison](Evidence/PartitionStates.json) records identical active part bodies and delta differences only at byte 45, with its independent probe retained alongside the receipt.

`Core/RectangleOnly/BodyRoster.py::ProjectRectBody` applies the semantic roster after document construction. The Adapter change is one import and one composition call. The legacy `OrdinaryRead.IsEmptyPart` and `IsEmptyStream` stay unchanged.

The new path rewalks the actual selected configuration and complete resolved history. It requires the one exact native/public sketch, no operations, no cut source, no unresolved scope and the fully typed system-prefix feature roster. Source and public roster cardinality and IDs must match, including the actual principal datum, document Origin and profile. An additional unrecognized modeling owner therefore blocks this new claim even if it is absent from `Model.operations`.

A decoded nonempty B-rep blocks body removal. The selected partition is also decoded independently for this contradiction check in design-only mode. Unknown partition state is not declared empty: all native payloads and source bytes remain retained, and the document receives `sldprt.rectangle_partition_unqualified`. No output acceptance flag is promoted.

The approach follows the already documented [standalone circle boundary](../../solidworks/records/CircularSketchOnly.md), which distinguishes complete body ownership from a save-state fingerprint. Truncated or malformed input retains its existing fallback/refusal. Proven sketch history can retain unknown ghost/trailing/missing partition state without inventing a solid; the explicit notice and original source bytes are checked. Actual solid and extra/unknown history contradictions retain a body or refuse admission.

## Reproduction

Use the authored-source frozen reader `/private/tmp/KitSwRectangleFinalReader20261204`. It is `git archive` of the full accepted `448a1ee69` revision with the two reviewed production files applied. `SourceCustody.json` records those exact patch hashes. The report seals 3,721 imported reader and applicable data files, all four local research tools, and its unchanged shared correlation primitives in `SolidWorksCutSemantics/Verify.py`.

The two input bundles and 12 native member hashes are checked against the existing raw capture reports and independent verification receipts. The filtered truth is compared back to raw API observations. Healthy controls remain checked. No private native archive or vendor software is published.

```sh
.venv/bin/python re/CadCampaign20261204/SolidWorksRectangleSemantics/Verify.py \
  --reader-root /private/tmp/KitSwRectangleFinalReader20261204 \
  --evidence-root /private/tmp/KitSwResume20261204 \
  --pins re/CadCampaign20261204/SolidWorksRectangleSemantics/Evidence/SourcePins.json \
  --output /private/tmp/UnusedRectangleSemanticVerification

.venv/bin/python re/CadCampaign20261204/SolidWorksRectangleSemantics/ProcessChecks.py \
  --reader-root /private/tmp/KitSwRectangleFinalReader20261204 \
  --evidence-root /private/tmp/KitSwResume20261204 \
  --pins re/CadCampaign20261204/SolidWorksRectangleSemantics/Evidence/SourcePins.json \
  --output /private/tmp/UnusedRectangleSemanticProcesses
```

[Baseline report](Evidence/BaselineReport.json): `c4212743a3736fae1d6e2aa539875d1ccc3b6ca2b430f3476e18ca08aa0e018c`.

[Repaired report](Evidence/RepairedReport.json): `267570950b9b8eb656c349e5bce29a3b271f1d227c1d69be54674619dca68e12`.

[Source/data pins](Evidence/SourcePins.json): `99dcb972fabef80ca0aa7f97e445fd9a1d7366bb3f614d461d4b5ac81db1e195`.

[Process checks](Evidence/ProcessChecks.json): `4f6a0b024685356fc95d2299888e5c63a2468a8e3d52231e0c2dc24c43020ddf`.

The native solver status, unsupported record domains and retained partition state do not become fully decoded through this comparison. The count of completed campaign features remains zero.
