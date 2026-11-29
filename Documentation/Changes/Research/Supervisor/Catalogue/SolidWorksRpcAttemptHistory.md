# Independent RPC recovery accounting

The supervisor counts prior recorded RPC failures for the current job generation and fingerprint.
An unrelated runner failure or shutdown timeout does not consume the single RPC recovery allowance.
The existing total attempt budget still applies.

The A03 adapter reads historical attempt receipts in a fenced read transaction.
It verifies receipt identities and content hashes before inspecting recorded exit status 71.
History survives supervisor restarts and separate supervisor state directories.
Custom adapters must supply `CountRpcLoss(claim)` for this recovery policy.
Without that method, the supervisor rejects an RPC failure explicitly instead of assuming unused recovery credit.

The existing process scenario now includes runner failure followed by RPC loss, shutdown timeout followed by RPC loss, and repeated RPC loss.
The scenarios use the actual controller, supervisor, and owned child processes.
The process scenario passed on Python 3.14.7 using the pinned environment: one test passed in 21.83 seconds.
Command: `uv run --locked --extra dev --python 3.14 python -m pytest tests/Research/CaptureResilience/CaptureRecoveryTests.py -q`.
Black, whitespace checks, deterministic planning generation and planning freshness passed locally.
Remote PR CI and merge-group execution remain pending.
No native SOLIDWORKS run or CAD acceptance is claimed.

The bounded planning task is `CaptureRpcRecovery`, delivered through PR #381.

The first remote steering pass rejected the expanded fixture's declaration size.
Failure sequences now live in a focused `SelectMode` module.
The changed three-file steering check and Black check pass locally.
The same process scenario passed after the split: one test in 23.37 seconds on Python 3.14.7.
