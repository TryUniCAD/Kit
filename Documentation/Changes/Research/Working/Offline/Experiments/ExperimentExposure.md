# Reserve disjoint controls across the experiment queue

AUTO-3e belongs to Codex after #1064. The exit requires two same-recipe
requests to have disjoint baseline, edit and variant controls, with a
changed exposure withdrawing only the affected request.

Use the [queue settings](../GapExperimentQueue.md) with a complete
[exposure inventory](../../GapExposureHistory.md). No new option is needed.
The queue checks the selection from the matched ranking. Missing, held,
malformed or unchecked history yields exposure_held. Offline decisions can
continue. Previously verified returns retain their existing custody checks.

The pinned registry compiler excludes prior exposure, selected batches,
registry plans and controls from live or potentially charged requests. It
tries the default followed by the bounded seed range 256 through 511.
A pair requires two complete, disjoint control sets. Each request records
its source selection digest and both normalized token sets. The owner
still controls capture, and a reservation is not blind acceptance.

Withdrawal keeps the planned amount until the registry confirms charges.
The same decision stays withdrawal_held if the earlier request could have
spent any allowance. A zero-charge withdrawal allows a fresh pair. The new ID binds the prior
withdrawals so an old zero-charge report cannot release a later charge. Update
the owner's inventory when external capture history changes and rerank.
The queue cannot infer events absent from that inventory.

Source review traced RankGaps, GapExposure, CaseEvidence, request compilation
and the registry handoff. The shared process scenario now covers missing and
held history, two same-recipe gaps, a later exposure and zero-charge release.
No local tests, CI or native captures ran. Execution evidence remains pending.
