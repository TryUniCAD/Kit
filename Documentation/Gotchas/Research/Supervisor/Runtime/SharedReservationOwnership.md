# Reservation waits can be invisible to the supervisor

A worker may already own its report scope when another process holds
`Repair.lock`. The internal reservation retry then handles contention before
the supervisor sees it. In the [queue run](https://github.com/TryUniCAD/Kit/actions/runs/53318398031),
all three shared-lock processes timed out waiting for the status flag.

Report contention at the reservation boundary and check revisions again while
holding the lock. A changed checkout must leave the call budget untouched.
