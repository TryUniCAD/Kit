# Pytest module names collide across directories

Separate directories do not isolate un-packaged pytest module names under the
repository's default import mode. `Archives/Ladders/RecoveryTests.py` and
`NativeHosts/RecoveryTests.py` collided during full collection in PR #457's queue
candidate. Collecting either directory separately would miss the failure.

Use a unique basename for the un-packaged module. Keep complete-suite collection
in PR preflight and queue planning to detect cross-directory collisions.

[Failure evidence](https://github.com/TryUniCAD/Kit/actions/runs/47183715237/job/144529814359).
