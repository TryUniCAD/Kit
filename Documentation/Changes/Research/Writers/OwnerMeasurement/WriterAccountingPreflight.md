# Match charges during writer preflight

Follow the [journal preflight](WriterJournalPreflight.md) and add both `--ledger` and `--ledger-sha256` to CheckWriterAttestationPrerequisites.py. Use a standalone snapshot outside the sequence directory. Preserve its digest separately. Keep the original absolute phase-input path and supply all the decision predecessors in order. The [ledger requirements](WriterChargeReconciliation.md) apply throughout the check.

The command compares the original phase inputs, attempt identity, terminal digest and six dispatches. Each charge must match the role, ordinal, target, request and starting decision in the journal. A match adds `offline_checks.charge_reconciliation` to the report. Omitting both ledger options preserves earlier diagnostic use. Incomplete or inconsistent evidence stops the check.

The report stays pending. It cannot authorize capture, replace native measurement, establish a write or approve a part.

A Windows exercise passed 22 synthetic process checks, including three legacy comparisons and fourteen refusals. The bridge used an offline ledger fixture. A separate six-worker ledger matched its own dispatch history and failed cross-attempt substitution. The combined journal exercise also rejected replacement of an earlier worker log during the second or sixth dispatch.
