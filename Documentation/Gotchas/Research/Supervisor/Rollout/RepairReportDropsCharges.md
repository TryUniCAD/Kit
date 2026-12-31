# A running repair pass can lower the reported charge

Recovery can detect a stale budget while the supervisor still runs. The next repair pass can read that budget and publish a lower total before the supervisor stops. A second comparison then accepts the stale budget.

Keep the higher total from the staged report in the deployment journal. Close the allowance before clearing that total. The [deployment check](../../../../Changes/Research/Supervisor/Rollout/DeployStagedGeneration.md) reproduces the interruption in `race`.
