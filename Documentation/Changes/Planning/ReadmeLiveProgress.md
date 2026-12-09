# Live README feature progress

The README embeds separate SOLIDWORKS and Fusion progress bars using the UniCAD logo cyan `#6FE2FF`.
Each bar counts Not completed, Complete awaiting verification and Verified feature scopes.
Selecting a bar opens the feature list for each state.

The scheduled workflow fetches the organization project and publishes generated data to `progress-live`.
Routine updates require no README commits or PRs. Main remains protected by the normal delivery workflow.
The [tracking guide](../../Planning/ReadmeProgress.md) describes status mapping, evidence, credentials and manual refresh.

The requested view counts native In Progress features as Complete awaiting verification.
Native Done also counts as Complete unless explicit full feature verification is recorded.
Explicit feature verification requires revision-pinned evidence. Bounded children do not qualify parent features.
Counts cover tracked scopes, with equal weighting, and can change when the project inventory changes.
GitHub scheduling and image caches can delay freshness; each bar displays its successful fetch time.

## Verification

Process coverage runs the generator and publisher as separate processes against project-response fixtures and a real local Git remote.
It covers the three categories, escaping, duplicate scopes, invalid evidence, empty inventories and preview publication refusal.
The tests are part of the existing complete merge-queue suite under `tests/Research/Planning/Progress/`.
Remote CI, configured review, live export and publication evidence are pending at implementation time.
The scheduled workflow requires the repository project-read secret before unattended refresh can succeed.
