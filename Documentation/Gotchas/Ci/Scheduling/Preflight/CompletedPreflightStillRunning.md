# A finished preflight can still report an active check

A successful workflow normally leaves completed checks. During [PR #1007](https://github.com/TryUniCAD/Kit/pull/1007), the [first preflight](https://github.com/TryUniCAD/Kit/actions/runs/53199699519/job/164743762734) reported a success conclusion and a completion time of 2027-01-01 21:06:43 UTC. The Actions job and Checks endpoints still returned `in_progress` after 21 minutes. The [aggregate](https://github.com/TryUniCAD/Kit/actions/runs/53199697050/job/164743770038) correctly waited.

Compare the latest check, matching job, completed workflow and cleanup log on the same head. Once the stale status is confirmed, rerun the affected workflow and let the aggregate observe the replacement. The [second preflight](https://github.com/TryUniCAD/Kit/actions/runs/53199699519/job/164752250235) reported both `completed` and `success`. Keep the pending rule and the original workflow evidence.
