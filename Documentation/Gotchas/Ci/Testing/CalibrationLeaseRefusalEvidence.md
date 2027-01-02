# A stale lease does not identify its refusal cause

## Expectation

A failed calibration should identify why renewal was refused and whether the lease expired during the controller call.

## Actual behavior

[Queue candidate failure](https://github.com/TryUniCAD/Kit/actions/runs/47562700007/job/145807819190) retained only `stale_lease` and incomplete measurements.
The adapter discarded controller stderr on exit three.
The retained report contained no renewal timestamps or raw private lease records.
Controller fencing can also reject replaced, revoked, completed, or changed-input claims.
A passing preceding candidate does not prove a transient runner or service failure.

## Workaround

Inspect the bounded `controller_refusal` and timing fields in `lease_renewal_refused` events and calibration failure summaries.
Compare the renewal start and finish with the previous lease expiry and execution deadline.
Retain all existing acceptance guards and the failed outcome until the evidence identifies a cause.
The historical failure remains unattributed beyond the stale lease boundary.
