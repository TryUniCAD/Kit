# CF3 native failure diagnosis

Task `A08c-SolidWorksPrimaryFailure` is active, owned by Codex on
`codex/catalogue-primary-failure`. Delivery is [PR #489](https://github.com/TryUniCAD/Kit/pull/489), based on PR #478
head `7348c47b6b4d5e359f9dda5ed78a5c4e94723a8c`.
The scope is original build/units exceptions and separate document-cleanup diagnostics.
Dependencies are the existing configured capture and failure-aware timing recorder.
Exit requires compiler/process evidence, receipt inspection, current-head CI and configured review.
Native crash prevention and native acceptance remain unproven.

## Immutable evidence

All paths below are relative to
`.rescratch/CF3/Programme/Catalogue/NativeAttempts/18ee351be5ae57bc-e321cff4/Capture`.
The captured source is `.rescratch/CatalogueFloorReady` at
`e67d1217541b2f1dc831e460991e154f5c00651b`.
Original captures and source were read without modification.
No vendor process was launched, attached, inspected live, or stopped for this diagnosis.

| Evidence | SHA-256 |
| --- | --- |
| `first-5m70ma1c/Lifetime.json` | `4cc5adc4f987bd1cef50210e2b8678a88b98f35dffe137e5ce86b87ae006e1f5` |
| `first-5m70ma1c/Worker.log` | `cd187b5bcd5117d6a0d7183731c347206f96e54c653b497da0c088f6923684d0` |
| `f-1d6754fe/0/first-timings.json` | `4e60b382c3a25922d77c1267d70ae030af0707f088eb3c9fb40115263c18b01c` |
| `f-1d6754fe/Recovery.json` | `7f6e97f02aad82fba6c5ecfdfc8345247faf5b380a422cae9060b0247c5106a0` |
| `first-oewdgqdy/Lifetime.json` | `b386ecc25833680aa1b1a88463140c1555e37cac1c393bddf8b3ab25dcadafcc` |
| `first-xdbpfz2e/Lifetime.json` | `3ed68a0e57838968dff38490f188047a2d7d9696928db9b2827a678320760e64` |
| `DesktopUtilization.jsonl` | `a39accc626bf8a7bc56989147419fd73dee011fc09ff9c76467066b39a1961ab` |

## Confirmed observations

1. PID 15452 attached, measured both before-controls at volume 881814.348203801,
   then exited with native code 1. Its held exit was observed.
   The failed baseline-authoring stage lasted 43.9137645 seconds.
   The archived recipe directory contains no saved native file.
2. The retained exception is RPC `0x800706BA` at `ModelDoc2Class.GetPathName`,
   then `Close`, `BuildProgram`, `BuildCase`, `ProgramFirst`, `RunConfigured`,
   `RunBatch`, and `RunRetainedBatch`. Preference restoration also lost RPC.
3. `BuildProgram` calls `Close(Document)` inside a catch before its bare rethrow.
   An exception from that close replaces the caught build exception.
   This proves exception masking in this observation, not the initiating native API call.
   The same pattern exists in the units wrapper and legacy recipe builder.
4. PIDs 26328 and 37192 never attached. Each exhausted the 120-second owned-PID
   lookup while still alive and then underwent confirmed owned forced cleanup.
   `owned_rot=581` and `owned_rot=572` count `MK_E_UNAVAILABLE` lookup failures.
   They do not count registered objects. `global_rot=0` is an unused counter.
   No global COM lookup occurs. Both have `rejected_calls=0`.
5. Sampling recorded maximum private commit 2,540,437,504 bytes for PID 15452,
   45,715,456 for PID 26328, and 187,342,848 for PID 37192.
   Minimum host available commit during each lifetime was respectively
   27,868,299,264, 28,180,455,424 and 22,942,478,336 bytes.
   This does not demonstrate host commit exhaustion or identify a native failure cause.
   Sampling cannot exclude an unobserved short resource event.

## Unproven hypotheses and next measurement

The evidence does not distinguish an internal native defect, add-in failure,
startup modal, registration deadlock, contention, or another application condition.
The failures cannot be attributed to the recipe, resource cap, process concurrency,
or application preference restoration from these captures alone.
The successful retry does not prove a prevention mechanism.
PR #488 separately wires retry telemetry and cooldown. This change does not duplicate it.

The native owner must collect the next original-operation stack and the separate
cleanup failure after the active programme drains. Registration-timeout diagnosis
needs bounded observations of only the verified owned process before cleanup,
including any owned window/modal state and a startup-time sample.
Any modal remains an explicit failure. Do not dismiss unknown dialogs, attach to
a global object, or extend timeouts without evidence.
The original-operation stack may identify the next native API boundary to measure.
No decoder rule, CAD output or conversion support is qualified here.
## Repeated continuous-programme observation

The owner supplied an already completed failure receipt from
`D:/KitRuns/ContinuousCatalogue20261205/Catalogue/NativeAttempts/18ee372041e9097c-21a244c7/Capture`.
The frozen source is `D:/KitRuns/TrialProgramme` at
`bdc44435bbad1bbf73b096e3feddaf335d8ad0a6`.
PID 28384 attached, measured both before-controls, and exited with native code 1.
Its failed baseline-authoring stage lasted 26.935651 seconds.
`f-77c7804d/0/first-timings.json` contains the same `GetPathName -> Close -> BuildProgram` masking path.
`first-r5rn4ejm/Lifetime.json` SHA-256 is
`40146df54329b9a69d3bb6e53b08f5fab05ab58474035477e4b38c6be297b97a`.
`first-r5rn4ejm/Worker.log` SHA-256 is
`1dfe6a20d6581e11a291e84d3fcd52028f7b3e882088782fe6daca7ff6b9c686`.
These completed files were read only while the larger capture continued.
The repetition supports the need to preserve the original exception, without identifying a crash cause.
## Compiler-bound verification

At `f492f728d54eed1654a4b4318cd30d9dd3f52e1e`, the existing complete-capture
compiler/receipt process scenario passed: exit 0, `1 passed in 3.70s`, measured
command wall 4.8264779 seconds. No native application was launched or attached.
[CompilerBoundary.json](CompilerBoundary.json) retains source hashes, actual
receipt fields and exact limits. This confirms compilation and the existing
receipt scenario, including the additive null field. It does not exercise a
failed native operation followed by a failed document cleanup. The initiating
crash operation remains unavailable pending the owner-controlled next measurement.
