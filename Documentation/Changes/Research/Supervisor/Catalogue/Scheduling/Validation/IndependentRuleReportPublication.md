# Independent rule report publication

`IndependentRules.py` now stages its JSON report in a private sibling, flushes it and publishes it with an exclusive hard link. It checks that the output parent supports hard links before opening the exposure store. Existing outputs are not replaced. Use an unused report path in a private directory on a filesystem that supports hard links.

The probe cannot guarantee later publication. A competing destination, storage failure or interruption can occur after the gate changes the exposure store. Preserve the store and investigate before retrying; consumed evidence does not become unseen. A crash can also leave a temporary sibling. The directory entry is not explicitly synced, so this is not a power-loss durability guarantee.

A Windows Python 3.14 private process smoke used synthetic responses from substitute gate components. It passed held and qualified output, existing-path refusal, gate failure, missing parent and temporary cleanup. It did not exercise the real exposure database or native validation. No new rule qualification or CAD acceptance is established.

[Reserved SQLite names](../../../../../../Gotchas/Research/RuleReports/IndependentReportSqliteNames.md)
are rejected in the store directory, including case variants. A synthetic
freeze with a real SQLite store and substitute freeze result refused five
reserved destinations before creating a ledger. A normal report survived
closing and reopening the database.
