# A full Git fetch can outlast the low-speed interval

The checkout action retries a failed Git fetch. It cannot retry a command that has yet to return.
On [shard 14](https://github.com/TryUniCAD/Kit/actions/runs/52384598717/job/162034327083)
and [shard 12](https://github.com/TryUniCAD/Kit/actions/runs/52461508298/job/162291872490),
the last command fetched all branches and tags. Neither log showed a retry before the eight-minute deadline.
Both steps set a 120-second HTTP low-speed interval. The logs do not establish why the transfers stalled.

Check the last command before attributing a missing shard report to a test or a dependency.
With the [bounded retry](../../../Changes/Ci/Testing/ShardCheckoutRetry.md), inspect both checkout attempts and the revision verification.
Keep the full fetch. A [filtered checkout](DeferredBlobFetch.md) can defer a stalled download until Git writes the working tree.
