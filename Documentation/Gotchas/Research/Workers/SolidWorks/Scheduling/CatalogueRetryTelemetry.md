# Catalogue retry counters omitted phase failures

Expected: a confirmed owned registration timeout updates desktop admission telemetry and repeated failures apply its retry cooldown.
Observed: CF3 retained two registration failures in group recovery receipts, but the desktop summary reported zero registration timeouts.
The catalogue path classified `owned_registration_timeout` without calling the existing backoff. The backoff recognized `registration_timeout` only.

Inspect failed phase `Lifetime.json` and group recovery receipts when auditing older captures. Do not infer zero retries from summary counters.
The repair recognizes both classification names and records the backoff decision before replacement admission.
Native failure causes remain unproven.
