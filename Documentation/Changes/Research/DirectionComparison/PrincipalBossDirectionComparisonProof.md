# Offline principal-boss direction comparison

`DirectionComparisonProof.py` compares the frozen `principal-boss-direction-4`
rule with the measurements from an existing capture binding. Supply the original
frozen split, its adjacent `Requests` folder, and the original capture folder.
Supply the binding and both SHA-256 pins from the capture handoff. The frozen
commit must exist locally. Use a clean checkout of the pinned reader revision
with no extra files under `src`, including bytecode caches.

```sh
python -IB re/automation/InferenceGrid/Authoring/Independent/DirectionComparisonProof.py \
  --split SPLIT_JSON --split-sha256 SPLIT_PIN --frozen-revision FROZEN_COMMIT \
  --binding BINDING_JSON --binding-sha256 BINDING_PIN \
  --captures CAPTURE_FOLDER --reader PINNED_READER_CHECKOUT
```

The Python entry point is `compare(split_path, split_sha256, frozen_revision,
binding_path, binding_sha256, captures, reader)`. Use a fresh process for the
pinned reader imports.

The proof verifies all 12 source and measurement pins before invoking the rule.
Each pair must have healthy saves and reopens and a consistent two-depth change.
The volume change and centre-of-mass shift give one measured direction per pair.
The six pairs must cover both signs on each of the three principal axes.
The observer receives each save's raw bytes. `RuleGate.agrees` compares its
prediction with the measured direction for that pair.

The direct CLI is for synthetic fixtures only. For actual captures use
[the one-shot owner entry point](DirectionOwnerComparison.md). It checks
the prior evidence roster and claims controls before prediction.

The synthetic command prints one JSON report with both pins for each save and its comparison
result. Exit `0` means all 12 rows agree. Exit `1` means a disagreement or an
observer refusal. Exit `2` means an input or dependency failed its checks.

The report is diagnostic only. It keeps the binding's synthetic flag and records
native acceptance as unestablished. It uses the binder's recorded exposure check
and reads only the named evidence. The command needs no CAD session or model calls.

## Verification

The Windows Python 3.14 process smoke passed seven scenarios. The real pinned
observer refused the synthetic part bytes. A substituted observer exercised
agreement at both depths of all six signed axes and second-depth disagreement.
The command also refused inconsistent centre measurements and changed source,
measurement, and binding bytes.

## Related information

[Capture requests and binding](../Working/Offline/PrincipalBossDirectionCaptureRequests.md)

For an owner-only run with persistent reservations, see [one-shot comparison](DirectionOwnerComparison.md).
