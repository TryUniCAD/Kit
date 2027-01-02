# Serializing repair evidence publication

Catalogue jobs with the same revision and repair profile still compare cases
and evaluate rules in parallel. They take the same publication lock before
updating shared evidence. A waiting worker reports contention, observes pause
requests and checks its revision and catalogue again before publishing.

The archived intake is written before the current manifest. This lets a
supplemental worker find the original intake when the new manifest becomes
visible. No configuration change is needed.

[Queue shard 16](https://github.com/TryUniCAD/Kit/actions/runs/53329677396/job/165157505603)
reported an unresolved dependency after staggered publication. A Windows
replay separately showed a concurrent profile replacement failure. The
process check now identifies the remaining blocked snapshots, error classes
and missing rules on failure. Native capture and paid calls are outside
this offline check.
