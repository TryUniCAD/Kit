# Earlier review diagnostics could report success after a failed turn

The [review workflow](https://github.com/TryUniCAD/Kit/actions/runs/51455858903) succeeded and its diagnostics reported a successful process with a report available.
The [native review](https://github.com/TryUniCAD/Kit/pull/759#pullrequestreview-6488054067) withheld approval.
The [previous runner](https://github.com/TryUniCAD/Kit/blob/218701b09e38ac8832d59273a0183dc17b3a5c55/.github/scripts/Review/Runtime/Scoped/RunScoped.py) caught execution errors and [wrote a fallback report](https://github.com/TryUniCAD/Kit/blob/218701b09e38ac8832d59273a0183dc17b3a5c55/.github/scripts/Review/Runtime/Scoped/FinishScoped.py).
The outer process recorded success when the fallback completed.

Compare `ReviewCoverage/ReviewOutput/Diagnostics.json` with `ReviewUsage/Usage.json` from the same run.
This run recorded one `turn.failed`, no completed turn, `execution_status=failed` and `completion_reason=RuntimeError`.
The token counters were incomplete. The receipts do not identify the underlying service error.

Since [PR 760](https://github.com/TryUniCAD/Kit/pull/760), check `assessment_available` in the [diagnostics](../../../../../.github/scripts/Review/Runtime/Diagnostics/WriteDiagnostic.py).
Follow the [unscored report](../../Publication/UnscoredReview.md) for recovery. Only a new approval on the current revision clears the review requirement.
