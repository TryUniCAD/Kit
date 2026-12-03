# PR and merge-queue timing probe

This documentation-only delivery measures the existing CI path after native shard expansion. It changes no workflow, runtime, test roster, cache key, assertion or acceptance gate. Run normal PR checks and the native merge queue on the final accepted head.

## Measurement

Record the exact head, base and candidate revisions, workflow run IDs and attempts. Measure required PR CI from its final head-triggered workflow creation to the completed CI aggregate, and report the full check span including external analysis separately. Record reviewer duration separately from CI.

For the queue, record enqueue time, candidate creation, first job start and final aggregate/acceptance completion. Include scheduling, checkout, dependency setup, tests, scans and reporting. Report actual executed/reused test counts and eight native shards per platform. Preserve failures, cancelled attempts and retries; a successful attempt does not erase their user-visible delay. A documentation-only warm-cache result does not predict every code-changing PR, and one observation does not establish an average or causal speedup.

## Baseline and evidence

The accepted [native shard candidate](https://github.com/TryUniCAD/Kit/actions/runs/47102185886) at a45c617cca3845fe20862cfacd048313b195f793 passed all sixteen native shards and queue acceptance. Its acceptance workflow ran from 12:05:28 to 12:16:00 UTC on 3 December 2026. The earlier failed attempt lost a macOS artifact download before tests; that failure remains separate evidence rather than a passing test result.

Probe PR CI, configured approval, queue measurements and acceptance are pending. Results belong to the immutable final head and queue candidate, with linked GitHub run evidence. No deployment timing or production performance is claimed.
