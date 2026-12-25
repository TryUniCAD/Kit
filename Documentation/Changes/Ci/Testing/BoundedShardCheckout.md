# Bounded checkout for Linux test shards

The [merge queue workflow](../../../../.github/workflows/MergeQueue.yml) fetches file contents with the full Git history for each Linux test shard.
This keeps downloads in the [pinned action's fetch operation](https://github.com/actions/checkout/blob/3d3c42e5aac5ba805825da76410c181273ba90b1/src/git-command-manager.ts), which can retry a failed fetch.
Each shard verifies the requested commit, full history and absence of an origin blob filter before preparing its environment.
Shards that need sealed research inputs still fetch them separately.

Only the checkout step sets [Git's HTTP low-speed limits](https://git-scm.com/docs/git-config#Documentation/git-config.txt-httplowSpeedLimit).
Git aborts a transfer below one byte per second for 120 seconds. The entire step has an [eight-minute deadline](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#jobsjob_idstepstimeout-minutes).
An unsuccessful checkout fails the shard and blocks acceptance. Full fetches can transfer more historical data.

## Verification

Two candidates for [PR 786](https://github.com/TryUniCAD/Kit/pull/786) stalled [before tests started](../../../Gotchas/Ci/Shards/DeferredBlobFetch.md).
On the second candidate, all eight Gitleaks and five TruffleHog jobs used unfiltered full-history checkouts.
Their checkout actions reached the candidate commit in [23.2](https://github.com/TryUniCAD/Kit/actions/runs/51797424206/job/160132619190) to [37.8 seconds](https://github.com/TryUniCAD/Kit/actions/runs/51797424206/job/160132619142).
On [candidate 49e5150c](https://github.com/TryUniCAD/Kit/actions/runs/51803231607) all 43 Linux shards passed checkout and revision verification.
The [reader replay fixture](ReaderReplaySourceCopy.md) failed later on shard 8, so the suite did not complete.
