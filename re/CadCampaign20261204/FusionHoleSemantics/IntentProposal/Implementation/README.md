# Partial bound Hole intent handoff

The three existing API-saved controls now expose `BoundHole` through the public
partial Fusion SDK reader. This stage preserves actual diameter/depth/tip
bindings, source ownership, predecessor support topology, nonassociative point
placement and physical drilling direction. It does not qualify the current solid,
whole native graph, writer or feature family.

## Verified output

| Input                     |       Diameter mm | Depth mm | Tip radians | Point mm     | Drilling direction |
| ------------------------- | ----------------: | -------: | ----------: | ------------ | ------------------ |
| HoleBaseline              | 6.000000000000001 |        5 |           π | [10, 10, 10] | [0, 0, −1]         |
| HoleSimpleEditDiameterMm  |                 8 |        5 |           π | [10, 10, 10] | [0, 0, −1]         |
| HoleSimpleEditHoleDepthMm | 6.000000000000001 |     5.25 |           π | [10, 10, 10] | [0, 0, −1]         |

`IntentReport.json` records 264 comparison groups from six full/design-only reads,
with repeat reads and typed JSON roundtrips. These groups overlap the earlier
96-group Hole and 132-group getter observations; they are not additional features.
All three neutral outputs retain zero current bodies, no BRep, all original source
archive bytes, read-only status and the original unsupported-body diagnostics.
Native API current-body observations remain separate from this absent neutral
projection. Historical source-body selections do not invent current output IDs.

The actual source-derived selected face is the predecessor end face of the sole
source body. Typed component/body/fragment/history/serializer/state ownership,
complete face/edge/vertex recipes, tag chains, reciprocal controls and current
input stamps are checked before intent is composed. A stored +Z source vector
remains distinct from physical drilling −Z. The independent public point getter
is `Point3D`, not a vertex; the explicit mode is `non_associative_point`.

## Source custody

The authored snapshot is `/private/tmp/KitBoundHoleSource20261204`, based on
accepted commit `7d15202c3d7c4f97e26e2f316f86a171c257e098`, with exactly 23
production and four test overlays. Its 7,039-file custody roster includes 4,847
SDK source files. `FrozenSourceCustody.json.gz` expands to the exact
`SourceCustody.json` hash
`c65fac6924280508c97d852062accbfd3624fa4c562b40b9646b4cfa67be412e`.
The snapshot contains authored source and tests, without a fabricated Git checkout
or vendor runtime. Existing research inputs are linked separately and pinned.

Only two shared paths require stage isolation: `src/interchange/__init__.py` and
`tests/Interchange/Document/DocumentTests.py`. The snapshot removes exactly the
peer OffsetPlane import and registry/expected-set entry from each file. Live
combined files retain both approved Hole and OffsetPlane changes. The custody
records exact live hashes, isolated hashes and removed lines. ThinExtrude and
BoundMove expectations remain in the exhaustive registry test. Root owns the
combined SDK checks and selective staging of the isolated Hole bytes.

`SourcePins.json` records the actual imported SDK closure and all SDK data, while
verification guards every initial snapshot file before and after the run. Input,
native-fact and tool hashes are guarded separately. No production code reads
research facts, fixture tables, archive identities or cached mass properties.

## Reproduction

Use the task's Python 3.14 environment. Choose unused external outputs.

```sh
.venv/bin/python re/CadCampaign20261204/FusionHoleSemantics/IntentProposal/Implementation/VerifyIntent.py \
  --root "$PWD" --reader-root /private/tmp/KitBoundHoleSource20261204 \
  --output /private/tmp/UnusedHoleIntentVerification

.venv/bin/python re/CadCampaign20261204/FusionHoleSemantics/IntentProposal/Implementation/RunChecks.py \
  --root "$PWD" --reader-root /private/tmp/KitBoundHoleSource20261204 \
  --output /private/tmp/UnusedHoleIntentChecks
```

The verifier reproduces report hash
`f472310b38ddad905a6411c62b973deda6d95aec49816f886970dfa07e6cf07c`
and source-pins hash
`9973e595a3ae6c9f5f8d84348a6c020ffe342f126b7e6c23c51a424713a938e4`.
It checks live approved candidate custody in addition to the frozen reader. Root's
post-commit CLI replay binds the accepted implementation revision separately.

`Evidence/ProcessChecks.json` records 50 frozen SDK/archive/document checks,
91 existing Scale/Move compatibility checks and three live CLI checks, plus
Black, Pyright, Mypy and steering. The SDK/archive checks cover three genuine
controls, 11 typed archive contradictions, 14 whole-document contradictions,
two marker-preserved/stripped native/direct-FreeCAD writer refusals and 20
registry/document checks. CLI checks exercise strict refusal and the existing
explicit `kit research --offline fusion --allow-partial` boundary. The reader's
source guard is retained; there is no uncommitted-source bypass.

`Evidence/InitialHarness.txt.gz` reconstructs byte-exactly the first 50-pass/three-failure run: the
harness had incorrectly supplied `--allow-partial` to plain `kit decode`. The
corrected harness uses the existing research command. No CLI implementation,
source admission or acceptance policy changed.

## Decoded data and limits

Each `*.PartialDocument.json.gz` is the complete typed public partial document
from one already committed native control. Gzip uses mtime zero and no filename;
the verifier checks bounded 64 MiB decompression and exact typed roundtrip.
`SemanticSummary.json` and `IntentReport.json` record original input hashes,
compressed/uncompressed document hashes and lengths. These artifacts include the
already permitted original control payload, not private CAD or vendor software.
They are partial research outputs, not vendor-loadable generated CAD.

Strict native reading still refuses the unqualified operation sequence. Native
writing and direct FreeCAD writing refuse this model even after metadata removal.
Periodic vertex opcode 2, auxiliary schema/wholegraph closure, ACT tails, current
body projection, held-outs, other hole modes and generative native conversion
acceptance remain unresolved. Completed feature families: zero. No native calls,
commits, PR or Done status were performed by this worker.

The earlier `ModelFields.json` and `AuditIntent.py` remain historical read-only
proposal artifacts. The implemented model and all exit evidence are the explicit
current source roster, this packet and the independently indexed Native stage.

`Evidence/InitialHarnessCustody.json` binds the original failure log and its deterministic gzip. The raw log is preserved without deleting its captured whitespace; production source and comparison facts are unchanged.
