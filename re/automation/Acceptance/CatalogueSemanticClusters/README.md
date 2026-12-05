# Catalogue unresolved clusters and reserved recipe modes

Task `A08c-RecipeModeStatus` is active, owned by Codex on
`codex/catalogue-semantic-clusters`. Its delivery is [PR #491](https://github.com/TryUniCAD/Kit/pull/491).
Scope is exact classification of existing receipts and reporting reserved capture
modes separately from unavailable builders. Dependencies are the existing recipe
specifications, builder registry, mode guards and immutable catalogue receipts.
Exit requires the unchanged 62-case plan, real planner/controller process checks,
current-head CI and configured approval. Native/semantic qualification stays open.

## Fixed evidence boundary

The read-only run is `ContinuousCatalogue20261205/Catalogue`, from source
`bdc44435bbad1bbf73b096e3feddaf335d8ad0a6`.
`CatalogueResult.json` SHA-256 is
`fee072fa0c585e5bb6488201ba26caaf4161fb7db31e02d0a8c8de3a5855ce0c`.
`AuthoringPlan.json` file SHA-256 is
`fe8dfe7521c9b3714f3864b8b159b0e7702be9b330d839161ed13b601dce9141`.
Its separate `inputs_sha256` value is
`c62c4a8bf34495c9d6ae11a5cbe7a6f47b23a75de8252b2644093fbf3310e57c`.
These are distinct identities. All originals remain immutable.

The classifier reads only the 62 exact referenced result objects and verifies
their content hashes, completed execution receipts and job identities.
It does not decode CAD or use an application. [Summary.json](Summary.json)
retains the exact counts. Full per-sample details remain in task-owned scratch.

All 62 samples are native-verified and decode-unresolved. Their 570 archives
have 341 matching primary-depth comparisons and 15,359 matching names.
The 570 nonmatching names are the generated `Exploded Views 19` label.
The bounded native inventory finding on PR #470 does not authorize removal of
that source object. No feature or unresolved item is removed by this change.

The report also retains 14,638 native-only records, 15,208 retained-byte issues,
683 direction/frame issues and 215 uninterpreted native-code issues.
Of the latter, 180 are two-direction end-condition fields and 35 are up-to sketch
reference fields. Their actual native scalar values are not in these receipts.
Other inventory, native-acceptance and diagnostic gaps remain explicit.

`DecodeCapture` reduces unresolved evidence to path/reason pairs and publishes
neutral artifacts only for portable reads. This limits further field/value
classification without a controlled replay. No missing value is inferred here.
Existing reader repairs in PRs #469, #471 and #472 and the combined SDK candidate
`8459afb9b1fa97f587efb5392ebbd47a97a4fbbb` retain their separate ownership.

## Recipe prerequisites

[RecipePrerequisites.json](RecipePrerequisites.json) preserves every one of the
575 catalogue entry IDs with its family and explicit recorded prerequisites. Family prerequisites apply
unless a per-feature override is recorded.
The classification follows written specifications, registry membership and mode
guards, rather than a name pattern.

| Entries | Recorded cause | Required next work |
| --- | --- | --- |
| 325 | Outside the written recipe scope | Establish a reviewed recipe/contract extension and its document/family prerequisites before builder qualification. |
| 243 | Written recipe, no native builder | Implement its bounded typed authoring path and controlled save/edit/reopen/readback verification. |
| 7 | Registered in another evidence mode | Preserve qualification/holdout reservation; choose a different mode only under explicit scope. |

The seven entries use six existing recipe families: P02 has two catalogue
aliases, while P05 and four named revolve recipes have one entry each.
They are not newly implemented builders. No pending supported discovery case
was found: all 62 planned capture/decode jobs are already completed.
Replaying those captures cannot create missing recipe implementations.

## Bounded reporting repair

The new `authoring_mode_unselected` state includes `available_capture_modes`
from the same reviewed mode/application guards used for execution.
Unavailable builders keep `authoring_recipe_unavailable`.
Explicit case filters keep `not_selected`.
`MakeCase`, recipe authorization, sample payloads and capture execution do not change.
Reserved entries still keep complete catalogue coverage unqualified.

The parent-authorized plan-only process exited zero in 20.7786932 seconds.
[PlanProof.json](PlanProof.json) and [PlanSources.json](PlanSources.json) retain
its exact 62 IDs/payload comparison and source hashes.
Candidate preparation reports 10 planned entries, 568 unavailable and seven
reserved entries, with zero sample identity or canonical case changes.
No Store was created and no CAD process or decoder ran.
The first attempt failed before planning because the sparse checkout omitted
shared Fusion study imports. It is retained separately and is not a pass.
The planner/controller subset then passed all 16 checks in 118.33 seconds.
[IntegrationProof.json](IntegrationProof.json) retains the exact command and source hashes.
Its first attempt failed on sparse-checkout imports, not a planner assertion;
unchanged tracked imports were restored before the successful retry.
Remote CI/review remain pending.

## Reproduction

Use the exact original run, a trusted source checkout at its recorded revision,
and a new output directory outside both inputs:

```sh
uv run --locked python re/automation/Acceptance/CatalogueSemanticClusters/Classify.py \
  --run /path/to/ContinuousCatalogue20261205/Catalogue \
  --source /path/to/TrialProgramme --output /tmp/NewCatalogueClassification \
  --result-sha256 fee072fa0c585e5bb6488201ba26caaf4161fb7db31e02d0a8c8de3a5855ce0c
```

This records research status only. It establishes no portable completeness,
new native feature support, writer qualification or conversion acceptance.
