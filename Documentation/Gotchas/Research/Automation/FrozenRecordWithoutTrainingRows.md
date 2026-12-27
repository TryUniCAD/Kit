# A frozen baseline can outlive its training rows

A matching frozen record digest checks the record itself. It cannot
establish that the training rows survived a partial database restore.
In a synthetic restore, deleting two training rows left the original
records readable. Reservations then admitted both deleted identities.

Compare the active workers' sorted training sets to their frozen counts
and digests before selecting or verifying new cases. Restore a trusted
complete store after any discrepancy. See the
[training inventory procedure](../../../Changes/Research/Supervisor/Catalogue/Scheduling/Validation/FrozenTrainingInventory.md).
