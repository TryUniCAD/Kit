# Encoder worker custody

The round-trip observer atomically publishes a separate `Custody.json` for each
worker launched by `author` or `measure`. It records the parent-observed worker PID,
UTC launch and exit observation times, exit code, timeout status, and request,
record and log SHA-256 digests. A missing record has a null digest. The existing
native `Record.json` format and its separate SOLIDWORKS identity are unchanged.
Nonzero worker exits, timeouts, changed requests and changed records cannot be
admitted as successful phase results. An empty log is valid.

See the [qualification guide](../../../Reference/Research/Writers/CodecWriterQualification.md)
for the scope of the custody record. Direct `phase` invocations do not have a
parent observer and do not produce this file. Custody does not establish CAD acceptance.

Verification: a disposable non-CAD subprocess smoke exercised a successful worker
with an empty log and a nonzero worker that reported success. No native CAD run was made.
