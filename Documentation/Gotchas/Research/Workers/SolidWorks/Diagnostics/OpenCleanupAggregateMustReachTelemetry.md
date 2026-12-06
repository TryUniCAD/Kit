# An open cleanup aggregate must reach telemetry

Expected: if open, document cleanup and telemetry all fail, the final failure preserves all three causes.

Observed: [PR #529 review 6206839880](https://github.com/TryUniCAD/Kit/pull/529#pullrequestreview-6206839880) found that cleanup threw an aggregate containing the open and cleanup errors, but the outer `operationFailure` variable still referred to the original open error. A later telemetry failure in `finally` built a new aggregate from that stale reference and the logging error, losing cleanup evidence.

Assign the combined open/cleanup failure to the outer operation state before throwing it. Pass that same aggregate to telemetry so its failure retains the complete exception tree. The existing real-process telemetry proof now supplies combined open/cleanup failure while the telemetry file is exclusively locked, verifies both inner causes plus the logging I/O failure, and confirms that cleanup is not repeated. The final eight-writer, 640-record process proof passed in 15.2768711 seconds without a native CAD process. This does not measure native document closure.
