# Decode pinned Fusion research inputs

## Purpose and prerequisites

Decode committed F3D/F3Z assets with separate typed documents, evidence receipts, and a run summary.
Use Python 3.14 and a trusted checkout containing the pinned corpus Git objects.
Choose an unused output directory and asset paths from `re/automation/Corpus.json`.
No CAD application or model provider is required.
The [step register](AutomationSteps.md) owns implementation and qualification status.

## Procedure

Run the reader from the selected checkout:

```sh
uv run --frozen --no-default-groups --extra dev --python 3.14 python re/automation/FusionReader.py --root . --asset re/Fusion/Study/thinextrudes-c1632bcb5efe/ordinary_rectangle_control.f3d --output /tmp/KitFusionResearch
```

Repeat `--asset` for up to 1000 distinct committed inputs.
The direct entry point remains `re/automation/FusionReader.py` with the same reader options.
Use `--manifest PATH` for another supported manifest.
`--allow-partial` explicitly permits strict-first fallback and records any strict rejection.

## Expected result and limits

`summary.json` records every selected asset as decoded, rejected, or reader error.
Each decoded asset has a path-hash directory containing `document.json` and `receipt.json`.
Documents retain SDK serialization and pass typed reconstruction.
Receipts bind source bytes, SDK/tool fingerprints, options, hashes, and unresolved evidence.
The [decoder efficiency record](../../Changes/Research/Readers/Fusion/FusionDecodeEfficiency.md) describes the reuse of validated data and the byte comparison.

Exit `0` means all selected assets decoded.
Exit `3` means a published summary includes rejected or reader-error outcomes.
Exit `1` means the run failed before normal publication.
Existing output directories and symlinks are refused.
Files use `0600` and directories use `0700` where supported.

Inputs are bounded to 256 MiB, neutral JSON to 64 MiB, receipts to 32 MiB, and a run to 4 GiB.
Pin checks cover path, blob, size, SHA-256, and prefix.
SDK source changes detected during decoding reject publication.
`portable_complete` remains false, and native acceptance remains not established.
Both strict and partial research outputs carry `kit.research_read_status = unqualified` in document metadata. The public reader can open them for inspection. Public writing and conversion reject marked files before staging a destination. Regenerate older research artifacts to attach the marker.
Structural decoding and partial fallback do not qualify editable cross-format conversion.
[Direct adapter writes](../../Changes/Research/DirectAdapterWriteSafeguards.md) apply the same research and unresolved-source safeguards as registry writes.

The [strict reverse blind-prism reader](../../Changes/Research/Readers/Comparison/FusionStrictSignedPrism.md) accepts the bounded constrained metric-XY negative-distance P03 case after checking its signed parameter owner, selected loop, journal/snapshot geometry, native body ownership and mass cache.
It retains the complete V2 native state and its read-only marker.
The alternate YZ strict branch, marked and marker-stripped V2 writes, and V1 downgrade attempts retain their refusals.
This scoped admission does not establish general reverse-extrusion coverage, editable conversion or fresh-process native acceptance.

## Per-file outcome evidence

The remote corpus process check emits a complete census through `KIT_FUSION_CENSUS`. Set it to the unused file `FusionReaderCensus.json` directly in the working directory or system temporary directory.
The workflow retains it as `FusionReaderCensus-<attempt>`.
Each entry binds the source path, Git blob, SHA-256 and exact reader outcome.
The report also records corpus, SDK, tool and runtime identities.
Use the [census command](../../Changes/Research/FusionReaderOutcomeCensus.md) to compare two reports without decoding inputs.
Any changed outcome requires review, including an improved outcome.
The committed `re/automation/FusionOutcomes.json` baseline preserves the first successful remote report.
Every later corpus check compares its full outcome roster against that baseline.
The [guarded diagnostic changes](../../Changes/Ci/Testing/Refusals/CorpusDiagnosticTransitions.md) and [point-based Move records](../../Changes/Ci/Testing/Refusals/TrackingMoveDiagnostics.md) retain the original sources and partial modes. Every other difference requires review.
For [offset and hole refusals](../../Changes/Ci/Testing/Refusals/OffsetHoleDiagnostics.md), check the ordered features first. Then inspect the seed sketch for one coincidence and two driving dimensions.
For [mirror schema refusals](../../Changes/Ci/Testing/Refusals/MirrorSchemaDiagnostics.md), compare the class versions in the design segment before checking the sketch.
See the [baseline provenance](../../Changes/Research/FusionReaderOutcomeCensus.md#evidence-and-limits).
Aggregate success counts do not establish a per-file baseline or semantic qualification.

## Recovery and related information

Fetch missing pinned commits, restore the intended manifest, or choose another output path.
Inspect per-asset reasons and implement missing codec knowledge instead of relaxing checks.

- [Separate installed CLI proposal](https://github.com/TryUniCAD/Kit/pull/119)
- [Reader source](../../../re/automation/FusionReader.py)
- [SOLIDWORKS reader](SolidworksResearchReader.md)

For a sketch with verified primitive membership, `fusion.geometry_child_ids` contains the native child ids in saved order. [Sketch geometry membership](../../Changes/Fusion/Features/FusionSketchGeometryRoster.md)

## Unconstrained native prism projection

The [bounded reader extension](../../Changes/Fusion/Readers/UnconstrainedNativePrisms.md) also admits unconstrained millimeter XY reverse and positive YZ rectangular prisms.
It retains the native absence of sketch constraints and validates the signed or datum geometry through the existing complete checks.
New projections are read-only, including after marker removal and native-state reprojection.
The [independent controls and process checks](../../../re/Fusion/RectangleRecovery/README.md) record the measured numerical comparisons and remaining refusals.
This does not qualify general placement, native writing, complete semantics or editable conversion.

## Saved scale semantic evidence

The [bounded scale decoder](../../../re/CadCampaign20261204/FusionScaleSemantics/README.md) projects two saved native states through the legacy research reader.
It retains the live scale-factor dependency, selected origin, preceding source body and cache-verified final geometry.
The source-bound replay compares these fields with independent native measurements.
The [exact saved scale declaration](../../Changes/Fusion/History/SavedScaleNamedSchema.md) now qualifies its version-3 named graph profile.
The [bounded strict Scale baseline](../../Changes/Conversion/Fusion/History/FusionStrictScaleBaseline.md) now admits the closed sketch → extrusion → uniform Scale profile after complete schema, per-entity graph, selected body/origin, dependency, auxiliary and derived-geometry checks. Its source-bound replay verifies 53 strict baseline native facts separately from the retained 114 legacy partial comparisons. Complete neutral JSON and native state roundtrip exactly; writer gates retain their refusal.
The saved edit still refuses its two uninterpreted ACT-tail bytes, and all six older wider-profile controls remain strict refusals. Same-family holdouts, wider scale/center/history profiles, native writing and vendor conversion acceptance remain unqualified. Completed feature families remain zero.
See [target-style scale inputs](../../Changes/Fusion/History/ScaleTargetInputProjection.md).

## Partial bound Hole intent

The [partial Hole intent reader](../../Changes/Research/Readers/Fusion/FusionPartialBoundHoleIntent.md) exposes the exact simple blind flat-tip non-associative-point profile in three native baseline/edit archives. It preserves live diameter, depth and tip controls, the historical source body and predecessor support face, the actual point and physical drilling direction. Six public reads reproduce264 native comparison groups; source and parameter records, full JSON roundtrips and read-only flags remain traceable. Current curved body projection, strict whole-graph qualification, other hole domains, heldouts and native converted-output acceptance remain open. The attached decoded documents retain zero current bodies and all original unsupported diagnostics; writers refuse them even after metadata stripping.

For a fresh semantic-delivery checkout, prepare a [current candidate corpus](../../Changes/Research/Readers/Fusion/CandidateSemanticCorpus.md) after committing its source and inputs:

```sh
python re/CadCampaign20261204/SemanticDelivery/CandidateCorpus.py \
  --root "$PWD" --output /tmp/UnusedSemanticCorpus.json
kit research --root "$PWD" --offline fusion \
  --manifest /tmp/UnusedSemanticCorpus.json \
  --asset re/CadCampaign20261204/FusionNative/Inputs/HoleBaseline.f3d \
  --allow-partial --output /tmp/UnusedSemanticHole
```

The prepared manifest binds the 18 unchanged control blobs to the current committed Git tree. Historical manifests and capture source revisions remain preserved separately. Existing complete-history, input-blob and SDK-source guards remain required.

## Strict Move baseline

The [bounded strict Move reader](../../Changes/Conversion/Fusion/History/FusionStrictMoveBaseline.md) checks the complete dynamic sketch → extrusion → Move graph, actual saved seed constraints, live controls, source-body selection, historical snapshot roles, attributes and current geometry. Its accepted baseline retains all eight parameters and complete V2 native state. JSON and native-state roundtrips pass, and writer gates refuse the read-only projection even after metadata removal. The edited control still refuses its two uninterpreted ACT tail bytes.

The [current 18-input replay](../../Changes/Research/Readers/Fusion/CampaignCurrentFusionReplay.md) runs four parallel research processes and records one strict success plus 17 strict refusals. Explicit strict-first fallback preserves all 18 document/receipt pairs, including 17 partial projections. The separate [ACT measurement admission](../../../re/CadCampaign20261204/FusionActTail/Admission/README.md) verifies five exact native exports without assigning meaning to their retained tail values. None of these stages completes a feature family or qualifies generated conversion output.
