# Check intake names during a scoped folder attempt

When the worker command includes `--intake`, `plan-folder` adds
`intake_sha256` to the reviewed plan. Compare it with the independently
retained SHA-256 of the entire intake `Current.json`. Check the aliases
and all existing admission requirements before approving the plan.

Use the [scoped commands](ScopedFolderAttempt.md) with the scheduler and
worker from the same reviewed checkout. Keep the intake under exclusive
control. An earlier plan for an intake worker needs fresh review. Replacing
the worker can change the job fingerprint, so reconcile earlier attempts
before any dispatch.

The scheduler checks the listing during planning, before dispatch and
when settling the attempt. It passes the expected digest to the worker in
`GAP_INTAKE_SHA256`. The built-in intake gate checks the bytes it parses
before opening each staged part. An ordinary wake clears that variable.
Custom workers must enforce the same check themselves. A plan without
`--intake` omits this field.

A changed listing requires a new plan and review. A new plan alone does
not authorize another attempt or establish earlier custody.

## Process checks

Run `python -IB CheckFolderPlan.py` from the independent authoring directory.
A renamed source invalidated the previous plan before ledger creation.
The new plan selected only the requested job, respected a stop and suppressed
repeat launches. The ordinary wake still ran the other job.

A separate synthetic Windows exercise replaced an alias after launch.
The intake gate refused it before opening the part and admitted the unchanged
control. A matching SDK exercise read four Comments records across three
generated parts. The decision remained open. No original or unseen cases
were read in these exercises.
