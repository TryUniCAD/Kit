# Verify isolated writer rebuild evidence

`VerifyWriterRebuilds.py` verifies a pinned six-phase owner handoff and repeats
the guarded neutral generation in two fresh Python processes. It requires the
candidate, manifests, locator and epoch to match the phase custody and retains
both builds with a scoped digest record. It rejects missing or changed worker
custody, observation pins, build bytes or manifests before publishing its output.

Follow the [qualification guide](../../../../Reference/Research/Writers/CodecWriterQualification.md#verify-two-independent-rebuilds-offline)
for inputs and usage. The verifier does not issue a measurement receipt or assert
native acceptance. Existing measurements must be retained separately and write
verification remains pending.

Verification: two independent synthetic guarded worker processes generated matching
candidate bytes and manifests. This smoke used no CAD application, native evidence,
private validation data or paid service. Six-phase integration and native acceptance
remain unverified.
