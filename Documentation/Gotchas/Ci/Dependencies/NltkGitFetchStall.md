# A frozen sync can stall on a Git dependency

A frozen lock fixes the source revision. A runner without that source in its cache still has to download it.
On [native compatibility shard 1](https://github.com/TryUniCAD/Kit/actions/runs/52381640472/job/162023531178)
and [CI policy shard 3](https://github.com/TryUniCAD/Kit/actions/runs/52388117908/job/162045551584),
uv started the pinned NLTK Git update without logging completion before the job deadline.
Cleanup stopped Git's HTTPS process. Neither shard reached test collection.
The separate [shard 14 timeout](https://github.com/TryUniCAD/Kit/actions/runs/52384598717/job/162034327083)
occurred during checkout of Kit itself.

Use the [hash-pinned archive](../../../Changes/Ci/Dependencies/PinnedNltkArchive.md) of the same commit for NLTK.
If the digest fails, stop and compare the extracted paths and bytes with `git archive` at the pinned revision.
GitHub can [change archive compression](https://docs.github.com/en/repositories/working-with-files/using-files/downloading-source-code-archives#stability-of-source-code-archives)
without changing source files. Verify any replacement digest before updating the override and regenerating the lock.
Keep digest verification enabled.
