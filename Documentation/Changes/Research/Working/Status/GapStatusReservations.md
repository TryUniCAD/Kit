# Hold groups and repair reservations

PipelineStatus groups blocked jobs by the exact decision and reason. Use
`--limit` to limit both text lists. JSON retains every group and individual
item. Counts indicate repeated symptoms and do not establish a shared cause.

Add `--model-calls` to reconcile the whole controller store with GapCostReport.
The ledger counts describe recorded settlements and outstanding reservations.
Reconciled calls have matching usage evidence. Conservative held calls include
the full reservation when attribution fails. These are separate views of the
same attempts. Do not add them together or infer a remaining budget.
Missing ledgers and unreadable evidence report unknown. Actual USD stays null.

Example from the independent authoring directory

    python -B PipelineStatus.py --store STORE --model-calls --limit 3

Use store mode for a read-only cached view. Config mode can reconcile leases.
A cached Windows process check found a group of twenty identical folder
holds. The ledger recorded one settled call and two reserved slots. Two
legacy attempts lacked unique attribution, so the conservative view held
four slots. A private store with no budget returned unknown. Both checks
reported zero register errors. Neither verifies current CAD progress.
