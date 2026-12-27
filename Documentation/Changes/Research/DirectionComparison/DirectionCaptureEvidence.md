# From a sealed direction fixture to an owner comparison

After the [owner capture](DirectionFixtureOwner.md) settles, keep all inputs in the
restricted workspace. Use an external copy of the frozen split directory matching
the fixture profile. Prepare a [comparison request](DirectionOwnerComparison.md)
with the following changes.

- Omit `binding_sha256`. Use the absolute path of `Binding.json` beside the split
  as `binding` and the fixture's `Parts` directory as `captures`.
- Supply `fixture` with the absolute `profile` path and its `profile_sha256`,
  the original owner status digest as `snapshot`, and the independently retained
  digest of `DirectionReport.json` as `report_sha256`. The top-level `snapshot`
  remains the path to the exposure snapshot.
- Pin this input before execution. Preserve the existing exposure database and
  provide the complete prior history and selection roots.

```powershell
python -IB re/automation/InferenceGrid/Authoring/Independent/DirectionFixtureEvidence.py --request PATH --request-sha256 SHA256
```

Exit 0 produces `DirectionRequest-<input SHA256>.json` in the owner store.
Pass that file and the returned `request_sha256` to `DirectionOwnerCheck.py`.
A repeat preparation before consumption checks the existing bytes. Exit 3
means held. Preserve the ledger and investigate before retrying.

The handoff checks the clean reader and current exposure inventory, replays the
sealed phase receipts offline and joins all twelve save and measurement digests.
The comparison rechecks fixture custody before observing and before writing its
private report. These checks rely on trusted owner storage and independent pins.
They neither authorize capture nor grant blind eligibility or native acceptance.

A private Windows smoke simulated both phases, the archive reader and direction
observations. The CLI reproduced the same request, allowed one comparison and
held a repeat. Stop, modified report, changed sidecar pin or bytes, edited output,
stale snapshot and consumed history all held. No vendor application ran.

After private settlement and independent review, use the
[direction preflight](DirectionPreflight.md) for a pinned vector evaluation.
