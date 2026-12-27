# Compare folder reads across a retry

Use [the six pinned inputs](CompareDecisionPair.md) as before. For a folder decision, the worker reports only fully read sources in `sources`. Every remaining scheduled digest must appear once in `refused`, with a reason. Refusals require unresolved status. When every read failed, at least one entry must record a reader error. A refusal by the admission gate alone supplies no reader evidence.

The report pairs contributing source lists and refusal records in before and after order. Repeated features can share a source. The set of contributing record digests must match the contributing source list. Other decision types retain the complete source requirement.

Two synthetic scheduler pairs changed from three contributors to four after a simulated reader failure cleared. Three complete-read controls separated capture changes from finding changes. The portable [process smoke](CheckDecisionComparison.md) also compared a failed read with a successful one and rejected invalid rosters. Both closure and repair credit stay false. No actual part was retried.
