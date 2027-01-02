# A filtered fetch can leave checkout waiting for file contents

With `fetch-depth: 0`, Git can have the complete commit history while `filter: blob:none` defers file downloads until checkout.
The [pinned action](https://github.com/actions/checkout/blob/3d3c42e5aac5ba805825da76410c181273ba90b1/src/git-command-manager.ts) retries failed fetches. Its checkout command runs directly.

On [PR 786 at 4abc3e59](https://github.com/TryUniCAD/Kit/commit/4abc3e59ccba2221685cafcff1cd32edb587af75), [shard 5 on e7bf771d](https://github.com/TryUniCAD/Kit/actions/runs/51793273707/job/160119857829) and then [shard 10 on 0d81103f](https://github.com/TryUniCAD/Kit/actions/runs/51797424206/job/160133035902) finished the filtered fetch.
Both went silent at `git checkout --progress --force` for over 30 minutes. Cleanup terminated `git-remote-https` on each runner. Neither shard started pytest.
The logs identify the blocked operation but do not establish why the connection stalled.

Compare the last Git command and the first environment setup timestamp before investigating individual tests.
Use the [bounded full checkout](../../../Changes/Ci/Testing/BoundedShardCheckout.md) for Linux shards and keep the sealed history hydration for cases that require it.
