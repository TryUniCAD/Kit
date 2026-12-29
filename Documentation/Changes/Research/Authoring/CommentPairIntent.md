# Prepare the Comments Folder training pair

The research catalogue planner can describe an empty folder and one comment
on the same synthetic part. Both states share a configuration, folder, feature
owner and nominal P03 boss. The expected text is `KIT COMMENTS TRAINING 29`.

From the checkout root, select a new output directory outside the checkout.
Use Python 3.14 and the [research environment](../../../Tasks/ResearchCommandLine.md).

```sh
python -B re/automation/InferenceGrid/RunFeatureCatalogue.py --solidworks-catalogue re/solidworks/PlannerCatalog/Sources/FeaturePlan.json --author-samples --prepare-only --authoring-cases re/automation/InferenceGrid/Authoring/CommentCases.json --directory ../CommentTraining
```

Keep `Intent.json` with `AuthoringPlan.json`. The `comment_pair` object records
the intent and recipe hashes, the expected entries and the analytical geometry.
Use the plan input hash to bind both states to the same identities and revision.
The individual diagnostic IDs do not cover all shared identities.

Only the complete ordered discovery pair uses this path. The planner requires
the baseline grid and refuses native configuration. The public command and
builder registry are unchanged. No worker can resume this preparation.

## Verification

All six [catalogue process checks](../../../../tests/Research/Inference/Authoring/CataloguePlanTests.py)
passed locally on Python 3.14. The pair reproduced the synthetic intent bytes,
one body, 8,000 mm³ and a centroid of (20, 10, 5) mm as expectations.
The process prepared zero samples without a store or run record.
Execution and holdout requests failed before directory creation.

Native authoring, independent reopen observations, archive custody, reader
publication, unseen validation and original retries remain unverified.
