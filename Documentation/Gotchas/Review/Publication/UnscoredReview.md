# A completed review job can lack a code assessment

An author expects a soundness score to reflect a review of the code.
The [PR 600 review](https://github.com/TryUniCAD/Kit/pull/600#pullrequestreview-6487693715) showed 3/5 with no findings.
The [workflow](https://github.com/TryUniCAD/Kit/actions/runs/51449427380) finished successfully after the reviewer failed to return an assessment.
The [old finalizer](https://github.com/TryUniCAD/Kit/blob/218701b09e38ac8832d59273a0183dc17b3a5c55/.github/scripts/Review/Runtime/Scoped/FinishScoped.py#L25-L35) supplied that score.

The [later review of PR 759](https://github.com/TryUniCAD/Kit/pull/759#pullrequestreview-6488054067) repeated this result on a different revision.
Its [runtime](https://github.com/TryUniCAD/Kit/actions/runs/51455858903) recorded a failed turn and zero reviewer messages.
The client can create an [empty report file](../Security/EmptyAuthFailureOutput.md) before the service rejects a request.
Treat an empty file as missing and retain the original failure category.

Check `execution_status` and `completion_reason` in `Usage.json`.
Read `assessment_available` and the turn counters in `Diagnostics.json`.
The workflow status alone cannot establish that the reviewer assessed the change.
Use the [unscored report](../../../Changes/Review/Publication/VerdictReasons.md) to identify the recovery step.
Request a fresh review after resolving the reported condition.
