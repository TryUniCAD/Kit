# Test collection preflight

PR #457 failed queue collection because two un-packaged test modules were named
`RecoveryTests.py`. The native-host module is now `NativeRecoveryTests.py`.

Workflow quality now collects the complete suite on pull requests with the queue's
locked Python 3.14 environment, schema provenance check and sealed-input hydration.
This catches import collisions across directories before queue enrollment. It does
not execute tests or plan shards. Queue collection and every acceptance gate remain.
The CI phase registry requires the PR preflight and defers it on merge groups.

The observed failed collection took 13.58 seconds, collecting 9,591 cases before
rejecting the collision. Setup and fixture downloads add variable time; this narrow
PR duplication is explicitly requested to prevent another queue-only failure.

Evidence: [failed planner](https://github.com/TryUniCAD/Kit/actions/runs/47183715237/job/144529814359).
The collection job reads the trusted phase marker before setup, matching other
PR validation jobs. All 40 inline-phase process compatibility cases pass locally,
including denied and invalid marker rejection. Complete local collection passes
with 9,603 cases. Current-head remote verification remains pending.
