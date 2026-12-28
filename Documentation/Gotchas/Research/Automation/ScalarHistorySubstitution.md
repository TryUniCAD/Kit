# A valid scalar snapshot can omit earlier exposures

Checking the database against its own seal proves consistency of that
pair. A smaller, internally consistent history can remove an exclusion
and cause a previously skipped bundle to open on the same baseline.

Bind both independent file hashes when freezing. Require both again
before verification and use the exact same frozen code. Keep the
cumulative store and prior claims when establishing a new baseline.
Never use a fresh empty ledger as a substitute for missing history.

The [synthetic process check](../../../Changes/Research/Supervisor/Catalogue/Scheduling/Validation/ExcludeScalarSaves.md)
rejected a valid one-entry pair in place of a frozen two-entry pair.
The original pair still excluded the previously exposed variant.
