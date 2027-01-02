# Wcmatch security override

An ordinary `uv lock --upgrade-package wcmatch` retained 8.5.2 in the scanner dependency graph.
The [queue OSV scan](https://github.com/TryUniCAD/Kit/actions/runs/44842304309/job/136653444827)
then rejected the lock for [GHSA-53pm-wgxf-c6qf](https://github.com/advisories/GHSA-53pm-wgxf-c6qf).
The advisory was published to the GitHub database on November 20, 2026, so a later candidate can fail despite unchanged dependency inputs.

Require `wcmatch>=13.0.0,<14` through the uv overrides and regenerate the lock.
Retain the required bracex upgrade and verify the locked Python floor remains supported.
Keep Semgrep and the security scanners enabled to establish compatibility on the merge-group candidate.
Semgrep 1.187.0 still declares `wcmatch~=8.3`; lock consistency alone therefore does not establish path-selection compatibility.
The Semgrep job exercises its actual CLI and Python rule-level include and exclude filters against positive and negative files before scanning the repository.

The same repair also landed through [the main-branch security change](../../Changes/Ci/Dependencies/WcmatchSecurityUpgrade.md), with [independent OSV evidence](https://github.com/TryUniCAD/Kit/actions/runs/44841247170/job/136649880512).
