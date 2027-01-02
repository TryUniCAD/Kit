# Legacy supervisor fixtures need SQL schemas

The Windows CLI compatibility test first verifies that the installed CLI rejects an older supervisor protocol before any job state changes.
The test then starts the copied supervisor directly to verify that it can dispatch the same queued job.

The controller loads `FailureRecovery/Schema.sql` when it opens an existing store.
A fixture that copies only tracked Python files fails during `rotate-owner` with `FileNotFoundError`.
Include tracked SQL schemas alongside Python files in the copied automation tree.

[Windows platform job with the failure](https://github.com/TryUniCAD/Kit/actions/runs/53305412519/job/165080862570)
