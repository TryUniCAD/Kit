# Parallel PR and merge queue checks

The target is less than ten minutes per job, including runner pickup, checkout, execution and reporting.
Existing timeouts, protections and required checks remain in effect.
[Decoding data](../DecodingDataCi.md) keeps its shorter route.

## Work distribution

The trusted [resource marker](../../../../.github/CiResources.json) selects the Enterprise test budget.
The [scheduler](../../../../.github/scripts/Scheduling/SelectBudget.cjs) skips six possible API requests for rules and audit activity that cannot change this budget.

| Work                                               | Distribution                                               |
| -------------------------------------------------- | ---------------------------------------------------------- |
| CI policy on PRs and candidates                    | Four shards with a complete roster and a combined report   |
| PR conversion contracts and reviewer compatibility | Four pytest workers per job                                |
| Pyright                                            | Four threads with the same project configuration           |
| Enterprise Linux suite                             | 300 estimated test-seconds and at most 250 tests per shard |
| Enterprise platform processes                      | Twelve shards each for Windows and macOS                   |
| Native file and Windows research CLI compatibility | Eight shards per suite                                     |

The planner retrieves independent duration histories concurrently.
Linux shards select their dependency groups before the first sync.
CLI shards create a separate detached checkout at the candidate SHA and share the Git object store for historical inputs.
Sparse checkouts keep workflow selectors, reporters and code checks from downloading unused research assets.
The type checks retain research Python files and stubs needed for imports.

## History scans

Gitleaks sorts all commit IDs reachable from the selected revision.
Eight workers take every eighth ID from different starting positions.
Each worker passes batches of at most 512 IDs to [Git without ancestor traversal](https://git-scm.com/docs/git-rev-list).
Git reads each original patch with the existing history and change filters.
The historical exceptions, redaction and detection controls remain enabled.

TruffleHog applies the existing exclusions on each worker.
The first matching group owns each eligible path in this order.

1. `Documentation/Planning/Generated/BoardData.js`
2. `Documentation/Planning/Generated/BoardData.json`
3. Other paths under `Documentation/`
4. Paths under `src/`
5. All remaining eligible paths

Each worker excludes only the earlier groups in addition to the existing exclusions.
The last worker has no inclusion filter.
The native scan retains all fetched refs. Manual audits pass the selected SHA to `--branch`.
The [pinned scanner](../../../Gotchas/Ci/Audits/TrufflehogUpdates.md) keeps verified results enabled.
A failed matrix blocks both the corresponding named check and queue acceptance.

## Evidence and limits

On [queue attempt 1](https://github.com/TryUniCAD/Kit/actions/runs/47719487056/attempts/1), TruffleHog ran for 24 minutes 56 seconds and Gitleaks ran for 14 minutes 11 seconds.
The longest Linux test shard ran for 5 minutes 11 seconds.
[Windows CLI compatibility](https://github.com/TryUniCAD/Kit/actions/runs/47719487069/attempts/1) took up to 7 minutes 37 seconds per shard.
These are baseline start-to-finish durations. Add any runner wait when evaluating the target.

From [the baseline PR run](https://github.com/TryUniCAD/Kit/actions/runs/51450827226) at `637926830dcac11b0cf0ffc81301eb0d1b9153dc` to [the sharded run](https://github.com/TryUniCAD/Kit/actions/runs/51455291211) at `75f91bca6f7a2023fcd33b5d3b3bc7f407826c37`, conversion checks took 96 and 49 seconds respectively.
CI policy took 88 and 58 seconds, including the final report for all four shards.
These intervals start when the jobs become eligible after scope selection and include runner pickup.
[Python steering](https://github.com/TryUniCAD/Kit/actions/runs/51455291087/job/159006686658) rejected a 31-line scheduler check on the latter revision.
The repair inlines two single-use values and preserves every assertion.
Offline workflow analysis and JavaScript syntax checks passed for the changes.
Remote process checks cover scheduler decisions, missing reports and failed or skipped shards.

On `ef4256d88aa0782bf2507ab24bffc4333c69b78e`, all 54 GitHub Actions jobs that ran on the PR passed in less than ten minutes each.
These times include runner pickup, from job creation through completion.
[CI Agg](https://github.com/TryUniCAD/Kit/actions/runs/51455806190/job/159008427858) finished in 7 minutes 8 seconds.
[Python CodeQL](https://github.com/TryUniCAD/Kit/actions/runs/51455814413/job/159009043714) was the longest analysis at 5 minutes 36 seconds.
[Python steering](https://github.com/TryUniCAD/Kit/actions/runs/51455814428/job/159008455448) passed in 47 seconds.
The [four policy shards and their combined report](https://github.com/TryUniCAD/Kit/actions/runs/51455814336) finished in 56 seconds from the first shard's creation.
The [separate review](https://github.com/TryUniCAD/Kit/pull/759#pullrequestreview-6488054067) could not issue a verdict after a [failed model turn](../../../Gotchas/Review/Runtime/Diagnostics/ScopedTurnFailure.md).

A new merge group must establish scanner timings and acceptance.
Parallel jobs consume additional runner slots. A busy pool, large file history or single long test can still exceed the target.
