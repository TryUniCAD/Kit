# Preserve the existing uv lock revision during dependency repairs

Expected: a targeted package upgrade retains the existing lock format and unrelated package records.

Actual: regenerating the revision-5 lock with CI-pinned uv 0.12.5 wrote revision 3 and moved unrelated `lxml` dependency metadata.
This occurred during the PR #468 `filelock` security repair.

Use the documented uv 0.13.8 generator for this revision-5 lock, then verify it with CI-pinned uv 0.12.5.
Compare parsed package records and retain only the intended package change.
Do not edit the lock revision or package hashes manually.
The corrected regeneration retained revision 5, all other package records, and the seven-day cooldown.
The [security change](../../../Changes/Ci/Dependencies/FilelockSecurityUpgrade.md) records lock checking and frozen installation dry runs.
