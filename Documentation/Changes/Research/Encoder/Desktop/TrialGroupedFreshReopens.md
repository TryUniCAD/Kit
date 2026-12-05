# Group saved edits by desktop trial

The SOLIDWORKS desktop research command groups saved edits from the same
trial in one fresh verifier when they fit the file limit. If one trial has
more saved edits than the limit, separate verifier processes handle its
remaining files. Each saved file keeps its original case and edit index.
The report and recovery ledger keep the existing case order.

Use the existing desktop batch command. Under `--native-schedule phased`, fresh
verification starts after the editor stage. Under `--native-schedule staggered`,
a trial becomes eligible when all its editor outcomes are known. Each saved
file still requires its own editor's confirmed exit. Independent groups can
use any available native slots under the existing resource limits.

A trial with clean native reopen measurements for all its saved files writes
`NativeReopensProvisional.json` in its trial directory as soon as the last
required verifier group completes. This observation is provisional while file
and evidence binding, readback, independent geometry checks and the closing
control still govern publication of either writer receipt. The campaign
summary records time from command start to the first provisional native
reopen milestone, first passing trial and last passing trial. The actual
command elapsed time continues to include failed attempts and shutdown.

A staged, retained 24-trial run used four verifiers with 24 files per process.
Each verifier had one role from every trial. The stored process records place
the first verifier's exit 114 seconds before the last. Grouping by trial lets
one complete group deliver evidence covering up to six four-file trials.
The 114 seconds measure the old schedule. Measure a new licensed run to
compare actual wall time and provisional latency.
