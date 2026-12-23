# Planning fixture formatting and snapshot limits

The generated-review process fixture expected a complete planning input snapshot.
Its Python JSON indentation expanded the growing planning register beyond the unchanged 160000-byte per-file limit.
The reviewer correctly reported incomplete input, so the baseline assertion failed before the intended total-context budget scenario.
See [the failed PR preflight](https://github.com/TryUniCAD/Kit/actions/runs/47361387820/job/145139654298).

Serialize the fixture input as compact JSON before regenerating its derived views.
This preserves every field and the real reconstruction path while testing the intended context budget.
Keep all complete-input assertions and both byte limits unchanged.
The maintained planning register still uses its normal formatter.
