# Queue Python analysis can reject green PR scans

GitHub managed PR analysis and Kit queue analysis do not use identical query and
blocking contracts. PR #457 passed PR scans while candidate
`0c8018354fe48b91db07be2f2bec64027a91f90e` failed the maximal local-threat query
for paths from CLI arguments and environment variables.

Use the existing filesystem boundary functions before discovery and sidecar reads.
The focused PR path preflight now runs this query and the queue finding classifier.
It supplements the complete queue scan without changing its findings policy.

[Exact failure](https://github.com/TryUniCAD/Kit/actions/runs/47204358769/job/144604396071).
