# Recheck saved qualifications in the supervisor

Keep the existing independent cohort configuration and its pinned selector checkout, revision, baseline, exposure store and output directory. With a saved validation result or verification log, SuperviseResearch.py checks native owner availability and launches one managed inspection process. It leaves the original capture, selector and verifier idle. Direct [historical resume](SealedCohortResume.md) remains separate.

Read the independent_cohort worker in Supervisor.json. A recorded verdict describes the earlier run. Use the current qualification only while current_eligibility is verified and only for the listed qualified slots. A held report can contain individually qualified slots. A missing seal, changed evidence or lost ownership requires reconciliation. Preserve the log, report, original store and inputs.

The inspector checks the report seal, frozen training and inputs, capture plans and results, comparison tokens and measured case evidence. It opens retained controller ledgers as bounded private copies. Preserve standalone controller ledgers without SQLite companions. The supervisor rechecks file digests, absent evidence paths and ledger continuity before using the result. Long-running work spaces inspections at least 60 seconds apart. During that interval the earlier verdict supplies no current authorization. A final check can run when other work finishes.

Each field read uses a staging file. The supervisor reserves the exposure database for publication, rechecks guards, the report and the watched database version, and checks prior receipts again before reuse. This needs SQLite write access even though the reservation is rolled back. Contention defers publication. Preserve interrupted attempts for review. A receipt records an observation at publication time. It cannot grant ongoing permission after a withdrawal.

## Limits and checks

Keep inputs under exclusive owner control throughout inspection. File checks cannot prevent replacement after the last read. Historical selectors must support the current evidence contract. A failed check is a hold. See [cached evidence changes](../../../../../../Gotchas/Research/Automation/CachedCohortPublication.md).

Windows synthetic subprocess exercises covered owner contention, a delayed advice worker, stop and cleanup, cooldown, changed ledger state under WAL, field publication and replay after withdrawal. The exercises used synthetic inputs and substituted workers. They establish no native acceptance, unseen validation or retry of original parts.

See [Recheck training inventory before supervisor publication](CheckCachedRoster.md).
