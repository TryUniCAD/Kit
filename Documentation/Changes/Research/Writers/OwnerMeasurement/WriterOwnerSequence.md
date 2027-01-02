# Run the six writer observations under one owner

Call `RunWriterOwnerSequence.run_owner_sequence` from the trusted owner with the checkout root, absolute local phase input path and retained SHA-256, existing shared ledger and fresh local output path. Supply an exclusive ownership context that yields exactly `True`, an approval callback for the plan digest and role, a stop query, the explicitly selected parent observer and a terminal retention callback.

Hold ownership from expectation binding through retention. The bridge checks each decision and target, reserves a charge, rechecks stop state and verifies custody. The child owns the oracle mutex. The observer must implement the parent's `run_phase` contract with a precreated directory. The retention callback must independently store the phase digest and terminal journal metadata and return exactly `True`. A failure after charging requires reconciliation before further work.

The Windows process smoke exercised six synthetic callbacks, denial and interruption paths, mixed-case parents and remote output refusal. A stop after charge prevented observation and left the charge outstanding. No native capture was authorized. Use [accounting preflight](WriterAccountingPreflight.md) to check retained evidence. Measurement and acceptance remain pending.

Use the [live provider](LiveWriterProvider.md) for a pinned native owner run.
