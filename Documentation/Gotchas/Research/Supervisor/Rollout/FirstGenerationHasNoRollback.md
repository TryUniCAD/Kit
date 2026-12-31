# A failed first generation has no rollback record

A failed cutover records a rollback. A failed first start has no predecessor, so the journal can show a hold without a rollback record. An interrupted correction used to start the failed generation again.

Record the held generation before stopping for the correction. Keep it stopped while the pointer still names it. The [deployment check](../../../../Changes/Research/Supervisor/Rollout/DeployStagedGeneration.md) exercises both sides of the pointer change in `firsthold`.
