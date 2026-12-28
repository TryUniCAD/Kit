# A supervisor count failure can hide the affected attempt

The [outcome case](../../../../tests/Research/SupervisorSessionTests.py) used to attach the entire event list to its start-count assertion.
On [candidate e36bf4b8](https://github.com/TryUniCAD/Kit/actions/runs/51805594730/job/160159029682), both the console and [saved report](https://github.com/TryUniCAD/Kit/actions/runs/51805594730/artifacts/17856247633) abbreviated the list.
The case recorded seven starts instead of six. The report did not identify the extra job or whether a lease expired.

Use compact finish records to distinguish stale results from worker errors. Include the attempt number and the controller's stale flag.
The [supervisor](../../../Reference/Research/ResearchSupervisor.md#stops-pauses-and-stale-leases) renews after a third of each lease.
Several controller operations can outlast the [three-second fixture lease](../../Research/Supervisor/LearningFixturesNeedSampledFreshSessions.md) on a busy runner.
Use [longer leases for the outcome case](../../../Changes/Ci/Testing/SupervisorOutcomeLeases.md) and retain the separate short-lease tests.
