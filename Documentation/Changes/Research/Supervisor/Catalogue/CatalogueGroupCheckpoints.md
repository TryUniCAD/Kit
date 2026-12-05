# SOLIDWORKS catalogue group checkpoints

Fresh-process catalogue captures with `desktop_workers` seal each completed group
as soon as its author and independent verifier have exited and the normal verifier
has checked its native evidence. The seal retains the original group manifest,
case identities, controls, owner evidence, measurements, archive hashes and outcome.
A group that has exhausted its bounded infrastructure retries retains its rejection
with the evidence for confirmed process exit. Other groups can still complete.

Use the existing catalogue resume command with the original checkout and run
directory. Keep `NativeCheckpoints` and `NativeAttempts` together. When the
controller issues another attempt for the same capture job, the worker checks
the job fingerprint, configured host, native executables and source pins. It
runs the existing native evidence verifier again on the original files and
queues only cases without a sealed outcome. It rejects changed evidence and
retains hard rejections. Accepted bundles still pass through the usual
controller publication and dependency checks.

The original attempt, files and native owner records remain in their original
directories. Checkpoints apply to new desktop captures and compatible retries
within the same saved run. Earlier captures without a seal retain the existing
retry behavior. This workflow does not change controller retry limits or
qualify archive contents as portable CAD.

In an offline Windows process probe, a worker exited after writing a group seal.
The replacement saw three sealed cases and nine pending. After an independent
worker sealed all four groups of copied, path-rebound CD7 evidence, the normal
batch entry point revalidated all 12 cases and 106 original archive byte streams.
It started no native group and rejected a later archive mutation. This checks the
recovery boundary with retained native observations. A new licensed interruption
run and a matched whole-campaign timing are separate evidence.

The existing catalogue crash-recovery integration suite passed eight scenarios in
13.08 seconds, including restart after a sealed terminal rejection and refusal
if its confirmed-exit evidence changes.

## Task record

Task A08c-CatalogueGroupCheckpoints is in progress. The owner is the Codex
checkpoint agent on branch codex/trial-group-checkpoints. Scope is checkpoint
publication and recovery for independently verified SOLIDWORKS desktop groups.
The task depends on [group recovery PR #475](https://github.com/TryUniCAD/Kit/pull/475)
and the existing owned fresh-process verifier. Delivery is
[PR #483](https://github.com/TryUniCAD/Kit/pull/483). Restart and integrity
evidence, current-head CI and configured approval form the exit conditions.
The [live project](https://github.com/orgs/TryUniCAD/projects/1) tracks the claim.
