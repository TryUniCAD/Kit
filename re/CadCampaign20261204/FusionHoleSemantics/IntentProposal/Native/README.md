# Native hole positioning getters

This isolated evidence stage belongs to `CadCampaignFusionHoleIntentProposal`. The root executed job `227c32e6e04b626e83acf95a47939a09` in owned Fusion 2706.1.17 PID 6284. The child prepared the exact reviewed probe and independently checked its returned facts; it dispatched no native calls.

All three original committed files have a `PointHolePositionDefinition`, an actual `Point3D` point at `(10,10,10)` mm and a planar BRepFace support. The point form is non-associative to a vertex under the documented API contract. The outward support vector is positive Z and physical drilling is negative Z. Diameter, depth and tip parameters match the original recorded native values exactly, including floating-point internal cm/rad values.

At the end, the support face has five edges; before the hole it has four. The before-hole support uniquely matches the seed extrusion end face and sole participant/source body through actual API entity identity at that marker. No coordinate/name/mass selection, token-string comparison or cross-file temporary-ID assumption is used. Every original marker is restored; both unchanged healthy controls pass the unchanged canonical verifier. Save/export/model-setter counts are zero.

`HoleGetterReport.json` retains its exact raw bytes. The receipt is published as identical JSON with LF line endings; `ReceiptCustody.json` records its captured CRLF and published LF hashes. `OriginalGetterCorrelation.json` retains the raw-receipt comparison, and `GetterCorrelation.json` is replayed against the published receipt. `GetterCorrelation.json` records 132 comparison groups against the previously closed source recipe/parameter/frame proof. `VerifyGetters.py` reproduces the correlation and verifies the canonical control function, all four helper hashes, exact input hashes and exact authored probe embedded in the actual root wrapper. The wrapper remains private at `/private/tmp/KitHoleGetterWrapper20261204.py`; its SHA-256 is recorded. No raw CAD or vendor software is included.

```sh
.venv/bin/python re/CadCampaign20261204/FusionHoleSemantics/IntentProposal/Native/VerifyGetters.py --root "$PWD" --report re/CadCampaign20261204/FusionHoleSemantics/IntentProposal/Native/HoleGetterReport.json --receipt re/CadCampaign20261204/FusionHoleSemantics/IntentProposal/Native/HoleGetterReceipt.json --wrapper /private/tmp/KitHoleGetterWrapper20261204.py --output /private/tmp/UnusedHoleGetterVerification
```

This completes a native getter observation only. The partial bound-intent implementation is a separate active stage. Whole graph/auxiliary semantics, current BRep and periodic-vertex opcode 2, ACT tails, other hole/tip/placement/termination modes, held-outs and native generated conversion remain unqualified. Completed features: zero. Prior Hole, ACT and Scale packet indexes remain unchanged.
