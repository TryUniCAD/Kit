# Project planning imports do not dispatch decoder work

## Expectation

Setting a project's Agent or Runner field selects that scope for an autonomous decoder and updates it when execution finishes.

## Actual behavior

The checked-in importer reads generated repository planning records and synchronizes missing project fields.
It initializes native statuses from recorded states while preserving existing In Progress and Done values.
The local board copies handoff prompts and explicitly reports that runtime launch is unconfigured.
The catalogue runner selects explicit file inputs or saved catalogues.
It does not poll the GitHub project for its next scope or publish job receipts there.

## Workaround and evidence

Follow the existing agent workflow to select and claim a project scope.
Run the existing controller and research tools against that scope's actual source and prerequisites.
Update the owning register and project only after checking the exact exit evidence.
Keep decode completion, semantic qualification, writing and native acceptance separate.

This boundary was checked on main `3148537f5ee87f0a9e867386b6090f41a911e7a9` and the campaign's two requested dependency PRs.
See [the agent workflow](../../Planning/AgentWorkflow.md), [planning importer](../../../re/automation/Planning/Batch.py), and [catalogue runner](../../../re/automation/InferenceGrid/RunFeatureCatalogue.py).
