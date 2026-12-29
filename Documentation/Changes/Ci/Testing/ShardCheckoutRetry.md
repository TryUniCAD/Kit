# Retry a failed Linux shard checkout once

The [merge queue workflow](../../../../.github/workflows/MergeQueue.yml) gives each Linux test shard four minutes to check out the requested revision.
If the first checkout fails, the shard retries once with the same action, commit, full history, credential settings and HTTP limits.
The [runner](https://github.com/actions/runner/blob/v2.338.2/src/Runner.Worker/StepsRunner.cs#L295-L325) treats a step timeout as a failure and job cancellation separately.
The retry uses the first step's [outcome](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts#steps-context) before error handling.
A successful first attempt skips the retry. Cancelling the job stops the shard.

The retry has its own four-minute deadline and cannot ignore a failure.
Before environment setup, verification requires a successful checkout, the exact commit, full history and no origin blob filter.
The test plan, coverage report and acceptance gates are unchanged. No operator input is required.

## Verification

On two [affected candidates](../../../Gotchas/Ci/Shards/FullFetchTimeout.md), 87 successful Linux checkouts took 25 to 55 seconds.
The other two reached the previous 480-second step deadline before tests started.
Each new attempt allows more than four times the slowest observed successful checkout.
These measurements describe the previous workflow. A successful first checkout on a new candidate does not exercise the retry.

Local verification parsed both checkout steps and confirmed identical inputs, environment and action pins.
The verification script passed Bash syntax checking. Zizmor 1.33.1 reported no findings in the offline workflow audit and warned about YAML anchors.
