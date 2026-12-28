# Checked Fusion body mirror projection

The bounded reader projects one whole-body mirror about the component YZ origin plane.
It retains the original solid and creates a separate reflected solid.
The mirror definition records both body identities, the exact source selection, the plane, count, and stitch-tolerance bindings.
The preceding sketch dimensions and extrusion remain live dependencies.

## Checked source profile

The source contains one XY rectangular sketch, one positive untapered extrusion, and one body mirror.
The mirror has `Combine` false and two unsuppressed body occurrences.
Other feature sequences, planes, compute-control values, and body-selection modes fail closed.
These restrictions describe the admitted profile, not the complete legal Fusion domain.

The reader checks reciprocal feature, body, parameter, status, dynamic-update, and dependency ownership.
Both final cuboids derive from the source dimensions and the mathematical reflection.
The journal supplies an independent check of topology, placement, face names, operation lineage, volume, and cached inertia.
The four snapshot roles retain disjoint ownership: pattern source, extrusion tool, profile sheet, and sketch sheet.

## Use and limits

See [the bounded reader guide](../../../Reference/Research/FusionMirrorBodyRead.md) for the read procedure.

Use `open_document(path)` or `kit decode path --output Decoded.json` from the integrated checkout.
The [integration patch](../../../../re/CadMirrorStrict20261205/CentralBindings.patch.xz) records the required dispatch, serialization, validation, filtering, and writer-refusal bindings.
Initial verification used a copied SDK. The integrated checkout now contains these bindings.

The edited native save retains its unexplained ACT tail and is refused.
Existing source controls were exposed during research and are not unused holdouts.
Unused independent same-family qualification, complete enum interpretation, native output acceptance, and the full API family remain unfinished.
The writer remains read-only, and research decoding retains its unqualified marker.

## Verification

The [research register](../../../../re/CadMirrorStrict20261205/Register.json) identifies the task and its bounded exit.
The [replay report](../../../../re/CadMirrorStrict20261205/Evidence/Report.json) records exact source pins, controls, public SDK, CLI, and refusal evidence.
The integration suite uses genuine archives and framed semantic contradictions.
The [pinned mirror comparison](../../Ci/Testing/Refusals/MirrorSchemaDiagnostics.md) records fifteen partial reads with older class versions and the exact refusal for each.
No vendor application, native job, model provider, or donor writer runs in this implementation.

The [ownership repair](FusionMirrorOwnershipClosure.md) closes later identified snapshot, historical-state, and neutral geometry validation gaps.

## Public integration

The public SDK now registers this bounded mirror decoder and its neutral definition.
On `f56f47aeb3`, 162 archive, SDK and CLI cases and two registry compatibility cases passed.
The independent ownership and neutral geometry repairs remain required by this integrated path.
The source-bound replay uses the actual task checkout as both root and reader root.
The historical overlay receipts remain separate.
No unused holdout or native output acceptance is established by this integration.

## Edited archive comparison

Two runs at `ce28e90930c1a806c78315506be55e2f2f554184` produced an identical [seven-archive report](../../../../re/CadMirrorStrict20261205/Evidence/EditedAct/Report.json).
The [seed roster](../../../../re/CadCampaign20261204/FusionSeedSemantics/InputScope.json) supplies three baselines and four edits.
For each archive the comparison ran [ACT record inspection](../../../../re/CadCampaign20261204/FusionActTail/AuditAct.py) and [owner resolution](../../../../re/CadCampaign20261204/FusionActTail/OwnerBoundary/VerifyOwners.py) and checked every indexed stream after re-emission.
The existing fixed-roster commands cannot select just these seven files. The comparison used their underlying functions without changing either reference roster.

| Feature         | Edit              | Baseline typed end | Edited typed end | ACT bulk bytes |
| --------------- | ----------------- | -----------------: | ---------------: | -------------: |
| Body mirror     | Seed width        |              3,652 |            3,650 |          3,652 |
| Blind hole      | Diameter or depth |              3,224 |            3,222 |          3,224 |
| Top-face offset | Distance          |              3,224 |            3,222 |          3,224 |

All 72 records retained their typed boundaries. Each edit shortened a name by one UTF-16 code unit while the bulk length stayed fixed.
The two remaining bytes never matched the prior suffix. The final typed owner was a body in every archive.
That identifies the last record only. Keep all four edited files rejected until the save operation and independent controls establish how Fusion owns and writes the remaining bytes.

After the tracking compatibility repair, the integrated reader at `4b5483ed5d6292c0a3543683516c882b964547c8` passed 139 selected hole, offset, mirror, form and tracking cases.
See the [roster limitation](../../../Gotchas/Conversion/Fusion/Records/Storage/ActRosterDoesNotCoverEveryEdit.md) before repeating the comparison.
