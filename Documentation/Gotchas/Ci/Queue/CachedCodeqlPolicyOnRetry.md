# Failed-job retries retain the original accepted-policy selection

Expected: retrying a failed CodeQL language job after a policy repair merges selects the new accepted default-branch revision.

Actual: the successful scope-selection job is reused by a failed-job retry. [PR499 attempt2](https://github.com/TryUniCAD/Kit/actions/runs/47540282843/attempts/2) retained policy `32d8c3821b75b0e9fafede72fca0f4ab6b4b735e` even after `179d35c4111fa27165e63144b8d0612d97cccef6` reached main. The selector log retained its original execution times and checkout digest. Retrying only the C# job therefore did not exercise the newly accepted query configuration.

Use the supported whole-workflow rerun when an accepted policy or query repair changes. This reruns the successful selector as well as all analysis/publication jobs. Confirm the new selector checkout digest and exact query-pack versions before claiming the repaired scan passed. A failed-job retry remains appropriate when the accepted policy did not change.
