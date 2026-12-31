# Loss of a deployment journal can hide a failure

A stopped generation can look ready to start after the deployment journal disappears.
The stop marker alone cannot distinguish a failed start from an interrupted installation.

Keep `Deploy/FailurePolicy.json` with `Deploy/Journal.json`.
[Fix-forward recovery](../../../../Changes/Research/Supervisor/Rollout/FixForwardDeployment.md) checks the active pointer against the separate failure record under custody.
A surviving journal blocks a missing policy or a policy that omits a recorded failure.
If both records are lost, the pointer alone cannot prove which generations failed.
Restore the matching records from trusted evidence before recovery.
