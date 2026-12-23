# A completed scoped review can contain a failed model turn

The [review workflow](https://github.com/TryUniCAD/Kit/actions/runs/51455858903) succeeded and its diagnostics reported a successful process with a report available.
The [native review](https://github.com/TryUniCAD/Kit/pull/759#pullrequestreview-6488054067) withheld approval.
The [scoped runner](../../../../.github/scripts/Review/Runtime/Scoped/RunScoped.py) catches execution errors and [writes a fallback report](../../../../.github/scripts/Review/Runtime/Scoped/FinishScoped.py).
The outer process can therefore succeed even when the model fails.

Compare `ReviewCoverage/ReviewOutput/Diagnostics.json` with `ReviewUsage/Usage.json` from the same run.
This run recorded one `turn.failed`, no completed turn, `execution_status=failed` and `completion_reason=RuntimeError`.
The token counters were incomplete. The receipts do not identify the underlying service error.
Keep approval pending until the runtime recovers and a new review approves the current revision.
