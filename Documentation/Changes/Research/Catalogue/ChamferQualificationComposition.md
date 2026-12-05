# Chamfer qualification composition

This research candidate composes process-proven programme runtime `4c227cb0796aa022902766aead8187e03cbe72da` with the independently authored angle-distance chamfer builder from [PR495](https://github.com/TryUniCAD/Kit/pull/495), source `8c59e537f7b1c69561a97692c2b75f1c13373f4a`. It preserves the approved fillet implementation and recovery/telemetry/checkpoint behavior. The installed default and original capture stores remain unchanged.

The exact four-case input is `re/automation/Acceptance/CatalogueChamfer/Cases.json`, SHA256 `7d8f07b5c7911d0ca164c440263eaff5da2517a08bf91adf048205c8adb4bf0d`. Distances are 0.5, 2, 2.75 and 5 mm at fixed 45 degrees on the written block's unique vertical corner edge. The written baseline edit is 2 to 3 mm. The independent triangular-removal expectation is 7980 to 7955 cubic millimetres. This is qualification only; the wider distance domain remains provisional until controlled observations.

The builder must prove typed chamfer identity, distance side, angle, per-entity flip, unique semantic edge ownership, named driving seed dimensions/body, independent moments and controlled edit/restore/fresh-reopen observations. Unsupported modes and ambiguity are refused. No constants-assembly dependency or captured edge ID is introduced.

## Verification

The builder-only process selection passed 94 checks without CAD. The final composed compiler, refusal, planner and fillet compatibility selection passed all 94 process checks in 132.86 seconds (whole command 133.4185876 seconds), without CAD. Native application acceptance and semantic decoding remain unfinished. A source-pinned planning-only directory must prove four new cases with zero overlap before a separate unused directory can start the licensed oracle. Old sources and captures are reader-only and are never resumed or rewritten.

This addition does not promote discovery, claim portable conversion, alter a production milestone or authorize a merge. [The builder entry](AngleDistanceChamferAuthoring.md) and [per-entity flip gotcha](../../../Gotchas/Research/Authoring/ChamferFlipIsPerEntity.md) retain the underlying contract and limitations.
