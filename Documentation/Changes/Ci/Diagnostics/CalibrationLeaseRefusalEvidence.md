# Preserve calibration lease refusal evidence

A calibration queue failure retained `stale_lease` without the controller refusal or renewal timing.
The failure completed two of eight jobs and exited before the trial deadline.
The retained evidence cannot distinguish expiry, replacement, revocation, completion, or changed input identity.

The controller adapter now preserves up to 512 characters from a stale refusal.
Renewal still returns a stale result and completion retains the same stale boolean.
The supervisor records refused renewal start and finish times, elapsed seconds, previous lease expiry, and execution deadline.
Calibration failure summaries retain these fields through the existing bounded report path.
No command or configuration change is required.

Lease intervals, deadlines, ownership fences, result acceptance, assertions, and report size limits remain unchanged.
This change adds diagnostics and does not establish that the original calibration failure is repaired.

## Verification

[The original failed shard](https://github.com/TryUniCAD/Kit/actions/runs/47562700007/job/145807819190) reported a stale lease with worker exit zero.
[The preceding shard](https://github.com/TryUniCAD/Kit/actions/runs/47562416576/job/145806953696) passed the same calibration case on unchanged runtime code.
Those results do not identify the missed renewal cause.

The existing controller process lifecycle now checks the actual stale refusal after completing a claim through real controller commands.
Syntax parsing, Python formatting for changed test files, and scoped whitespace checks passed before publication.
Current-head CI, configured review, and instrumented queue execution remain required.
See the [failure evidence gotcha](../../../Gotchas/Ci/Testing/CalibrationLeaseRefusalEvidence.md) and [calibration guide](../../../Reference/Research/OfflineCalibration.md).
