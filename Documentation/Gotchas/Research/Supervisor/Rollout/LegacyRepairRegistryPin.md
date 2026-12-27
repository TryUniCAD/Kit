# Legacy repair settings may lack a registry pin

## Expectation

A repair configuration contains the registry digest needed to back up and rehearse its configuration set.

## Observation

A legacy rehearsal failed because the original repair settings named a registry without `registry_sha256`. Adding a digest to those settings would change the bytes being recovered and can invalidate their parent's pin.

## Workaround

Independently establish the registry digest and bind its exact path and digest in the separately pinned backup manifest. See the [recovery reference](../../../../Reference/Research/Supervisor/GapRecoveryRehearsal.md). This does not satisfy the separate rollout preflight's registry-pin requirement.
