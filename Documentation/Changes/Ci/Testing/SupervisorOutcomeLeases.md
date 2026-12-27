# Supervisor outcome fixture leases

The [outcome scenario](../../../../tests/Research/SupervisorSessionTests.py) gives its five runnable jobs 30-second leases.
This follows the [learning scenario](../../../../tests/Research/Supervisor/SupervisorLearningTests.py) so that other workers can start and settle between renewals.
The fixture still requires exactly six starts, one completion, one rejection and four retry outcomes. Only the crash job should start twice.
The test also checks for zero stale stops and reports each finished job, attempt, outcome, stale flag and reason on a count mismatch.

The default lease, attempt limits, worker deadlines and production supervisor remain unchanged.
The [stale lease case](../../../../tests/Research/SupervisorFenceTests.py) and the separate deadline case still exercise their original timing boundaries.

[Shard 33 of e36bf4b8](https://github.com/TryUniCAD/Kit/actions/runs/51805594730/job/160159029682) reported [one extra start](../../../Gotchas/Ci/Testing/TruncatedSupervisorEvents.md) in 26.162 seconds.
The original report cannot identify the cause. Black and Python steering passed for the revised fixture. Complete acceptance requires a new queue candidate.
