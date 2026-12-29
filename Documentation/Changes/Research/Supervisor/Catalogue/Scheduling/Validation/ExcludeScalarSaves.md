# Exclude prior scalar saves from independent verification

An archive used by the scalar learner can be absent from every active
worker's training rows. The independent freeze and verifier can now bind
the same closed scalar ledger and its seal. Any exact match on a declared
save excludes the entire case before a projection claim or bundle read.

## Operator procedure

Use a fresh baseline on an authorized working copy of the cumulative
exposure store. Keep exclusive custody of all files through publication.
Drain the scalar publisher, obtain a consistent closed snapshot and its
matching seal, and independently retain the SHA-256 of each file. Follow
the [inventory procedure](FrozenTrainingInventory.md) for the other freeze
arguments. Keep outputs outside all inventory and input locations.

From `re/automation/InferenceGrid/Authoring/Independent`, supply the
following four arguments once each after both the `freeze` and `verify`
subcommands. Use absolute paths and lowercase hexadecimal hashes.

```text
--scalar-store SCALAR_DB --scalar-store-sha256 DATABASE_SHA256
--scalar-seal SCALAR_JSON --scalar-seal-sha256 SEAL_SHA256
```

The freeze writes both hashes into the baseline. Verification requires
the same pair and the frozen verification code. To change either input,
freeze again with the full cumulative history. Legacy baselines continue
without these arguments. A legacy run cannot gain this protection by
supplying the arguments at verification alone.

The verifier compares the controller's archive names and hashes with
the checkpoint's measured saves before reading the bundle. Each match
contributes one case to the existing exposure count. The check covers
exact archive bytes only. Other exposure, ownership, disjointness and
native evidence checks still apply.

A held report returns exit 3. Invalid inputs can stop the run without a
report. Inspect the store before recovery. Pending claims remain consumed
and a report seal can commit before file publication. A seal records a
historical result. Current use requires matching scalar evidence and all
existing eligibility checks. [Automatic batch learning](ScalarBatchReplay.md)
can supply both pins. Keep guarded reports out of legacy caches and any
other workflow that does not supply and recheck both inputs.

## Process evidence

Two synthetic shell cases passed the inventory-backed freeze and reached
the verifier. A disjoint history opened both bundles. A variant match
opened only the other bundle. Both reports were sealed and held for
missing independent reopen or stock measurements. A valid one-entry
history substituted for a frozen two-entry history and a run omitting
the history both failed before bundle reads, with no report or logical
store change. Removing a variant from both archive maps while keeping
the original checkpoint also failed before any bundle read.

The exercises used synthetic controller and measurement records, inert
payloads and a fixture SDK. They establish no native result, original
retry, unseen eligibility or proof that a supplied history is complete.
See [history substitution](../../../../../../Gotchas/Research/Automation/ScalarHistorySubstitution.md).
