# Partial bound Fusion hole intent

The partial Fusion research reader now preserves the measured simple blind hole
intent in three existing native controls. `BoundHole` links the actual diameter,
depth and tip-angle parameters to the source body, predecessor support face and
nonassociative position. It retains the original parameter IDs, owners,
expressions, direct dependencies and internal centimetre/radian values.

The selected support comes from the source component, body, history state and
complete typed face/edge/vertex recipe. The point is `[10, 10, 10]` mm. The
outward support axis is +Z; physical drilling is −Z after the measured default
and placement controls pass. A planar origin is not used as the hole position.
The independently observed point getter is `Point3D`, so placement is explicitly
`non_associative_point`.

Use the existing explicit offline research boundary. It tries strict decoding first and permits partial intent only when strict decoding refuses:

```sh
kit research --root /path/to/Kit --offline fusion \
  --manifest /path/to/Kit/re/CadCampaign20261204/FusionNative/CurrentResearch/Corpus.json \
  --asset re/CadCampaign20261204/FusionNative/Inputs/HoleBaseline.f3d \
  --allow-partial --output /tmp/UnusedHoleIntent
```

The baseline now passes the bounded strict hole reader and contains the checked
current solid, complete source history and selected support. Both edited saves
still refuse strict decoding for their unexplained ACT tails; the partial
fallback retains zero current bodies, no BRep and its unsupported-body diagnostics.
Direct partial reads also retain that intent-only contract. A historical source
selection alone does not establish a current output body. Every research result
keeps the unqualified marker and read-only state; no writer acceptance is added.
See the [strict profile](../../../Fusion/Readers/FusionBlindHoleStrictProjection.md)
for its source, geometry and auxiliary checks.

Verification uses all three unchanged native controls, including independent
6→8 mm diameter and 5→5.25 mm depth edits. Six public full/design-only reads and
repeat reads agree with the recorded native controls and getter facts. The
integration suite checks actual archive contradictions, selection roles and
lineage, pose, operation, retained diagnostics, typed JSON roundtrip, writer
refusal and strict/partial CLI separation. The
[implementation packet](../../../../../re/CadCampaign20261204/FusionHoleSemantics/IntentProposal/Implementation/README.md)
records exact source custody, commands, results and decoded partial documents.
The separate
[native getter packet](../../../../../re/CadCampaign20261204/FusionHoleSemantics/IntentProposal/Native/README.md)
retains the independent API observations and controls.

The strict baseline closes its bounded graph, current body and auxiliary roles.
Periodic vertex opcode 2 belongs to the separate linear-pattern controls and is
not a blocker for these three hole controls. Edited ACT tails, unused held-out
inputs, other positioning and termination modes, generative native writing and
vendor conversion acceptance remain open. No complete feature family or CAD
acceptance is claimed.
