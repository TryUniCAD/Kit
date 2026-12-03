# Eight-way native queue execution

Trusted Enterprise candidates now use eight Windows shards and eight macOS shards instead of four or five. Historical resource markers keep their prior four/five counts, and manual audits retain four. Duration-based allocation still assigns every collected platform case exactly once. Native report validation accepts the additional supported count and requires every artifact, exact roster coverage, successful outcomes and a real platform pass. Queue aggregation recognizes all eight concrete shard names.

The native planner/report process scenarios now cover four, five and eight shards, with and without history. Each scenario also removes its final selection report and requires verification to fail. These processes run in PR policy CI, main cache warming and the complete candidate suite.

## Timing and cost

[The previous successful candidate](https://github.com/TryUniCAD/Kit/actions/runs/47076887222) needed 8 minutes 30 seconds from workflow creation to acceptance. Its slowest Windows shard took 6 minutes 38 seconds including setup (09:33:11–09:39:49 UTC). Security scanners finished before native reporting. More native shards reduce per-runner serial work; no assertion, roster, timeout or scanner is removed. Three extra hosted jobs per platform increase setup cost. GitHub still enforces the shared Enterprise runner allowance, including 50 macOS jobs; wider fanout can increase scheduling contention under load. This is not a guaranteed wall-clock reduction.

## Verification

Implementation starts from freshly fetched main f248019ec71500b1746d2d8dd9092e0d0e247bb0. Current-head PR processes and configured review are pending. New candidate timing is required to establish improvement; queue acceptance remains deferred without explicit merge authorization for this delivery.
