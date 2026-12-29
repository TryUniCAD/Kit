# Check frozen training before cohort preparation

The independent cohort checks its baseline and active workers' training
inventory in a read-only database transaction before opening a run
directory. The supervisor checks before dispatch and before reporting a
previously prepared cohort. The cohort checks again under the native
owner lock, immediately before native preparation and capture admission,
and before publishing a prepared result.

Use the existing [cohort configuration](../IndependentCohort.md).
The store must contain the pinned baseline and the same training
identities used to freeze it. Other exposure owners do not count as
training. If training changed, review the cumulative store and establish
a fresh baseline before preparing new validation cases. Preserve the
existing evidence and reservations.

The guard checks current membership at these boundaries. It does not
lock the exposure ledger for the duration of a native operation or prove
the original exposure inventory is complete.

## Verification

The shared research scope suite includes a process case for
`IndependentCohort.py`. It checks that matching training reaches the
native guard, then replaces one training token without changing the
count. It requires preparation, capture, and resume to refuse before
creating cohort output and verifies that the ledger bytes stay intact.
This fixture requires no native application. CI evidence is pending.
