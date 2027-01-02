# Generate composed neutral part candidates

AUTO-05 belongs to Codex on #121. The SOLIDWORKS encoder research adapter
now routes authored neutral documents to the existing sweep, chamfer and
linear pattern constructors. This adds a two-sketch swept boss, a blind
boss with a selected edge chamfer, and a plate with a raised seed, hinge,
direction plane and local linear pattern. Each constructor enforces its
own shape, support, configuration and selection restrictions.

Pass generate_candidate a typed neutral document, exact Windows locator
and written_at. For one edit supply parameter_id, value and unit using
the original driver's units. The writer updates the feature or sketch
geometry alongside its driver. Pattern counts also update explicit topology.
Only the swept diameter and path radius, chamfer dimensions, and pattern
count and pitch are eligible. Authored models cannot contain archive bytes.
A native input still needs a qualified projection into these families.

Offline generation on #121 base 2a5df64b86 produced these new unmeasured
research candidates. The digests below are SHA-256 prefixes.

| Model | Intent or change | Bytes | Digest |
| --- | --- | ---: | --- |
| DuctAlpha | 3.8 mm section radius on 32 mm path | 12128 | 11de61c3a16a |
| DuctBeta | 53 mm edited path radius | 12130 | a1ac44d12570 |
| DuctGamma | 9.2 mm edited section diameter | 12127 | e548bef5791f |
| PlateDelta | 4.25 mm equal setback | 10523 | 603034084347 |
| PlateEpsilon | 6.5 mm second setback | 10794 | 8c1dbf0b092f |
| IslandZeta | 36 degree forward pattern, three at 21 mm | 12110 | 33f652aa4586 |
| IslandEta | 41 degree forward pattern, count edited to four | 12148 | dc0cb2b8c51c |
| IslandTheta | 53 degree reverse pattern, pitch edited to 23 mm | 12144 | dfdaa56d1b79 |

The three patterns use a 154 by 146 by 6 mm plate, a 10 by 12 mm seed,
a hinge and a direction plane. Use [the native driver units](../../../Gotchas/Research/Encoder/PatternCountUnit.md).
All eight new candidates await independent native measurements.

## Four independently measured archives

At 954df2fa39f7ce629da3e9c52c89d434e0106b3f the research adapter also
generated four exact matches to existing native lifecycle records. Use
CPython 3.13.0 with zlib 1.3.1, prepare_generation_input with no edit,
then generate_prepared_candidate with the same locator and epoch.
The constructors take authored intent only. Compare the resulting bytes
to the independent records after generation. No native session ran here.

| Model | Bytes | Whole archive SHA-256 |
| --- | ---: | --- |
| SweepArcNear | 10528 | fd2aefd501b6d3eccf6db1ca3ff927bb50eead360ba29ccc42d2e80a2e96b3ed |
| SweepArcWide | 10526 | e5c7565141dac97b7a7c331a9c7317a3a1bfdfc217915319ec91af18e4f8b9da |
| EqualDistanceEdge | 8990 | 3d550644a3c0730f3204794d923e7351a6d82c95782d4d6570ce55cf0d8ccded |
| UnequalDistanceEdge | 9174 | e4fdfc9bf94e51fa2d6f0e2fd69e533539ce85f71f1a6283b119648fc7e696bb |

For sweeps use ProveSweepDocument.neutral_document with the two
[disclosed intents](../../../../re/tooling/sw2026/sweep_source/DisclosedSweepInputs.json),
density from that file, epoch 1794000000 and the
[measured locators](../../../../re/solidworks/records/SweepMeasuredPublication2026.md).
The [native record](../../../../re/solidworks/measurements/2026/OrdinarySweepColdNativeDisclosed02.json)
covers section and path edits in separate arms with rebuild, save and
fresh reopen, with controls across twelve processes. The local 3.14.6
environment emitted different 12075 and 12071 byte archives. Those
outputs have no matching receipt. Preserve [runtime identity](../../../Gotchas/Research/EncoderResourceIdentity.md).

For chamfers use [CompilePairCandidate.authored](../../../../re/tooling/sw2026/edge_chamfer_source/distance_pair/CompilePairCandidate.py)
with each disclosed CASES entry and its zero-based slot, epoch 1795331500
and the [measured locations](../../../../re/solidworks/records/ChamferDistancePairPublication2026.md).
The [native terminal](../../../../re/solidworks/measurements/2026/ChamferDistancePairDisclosedNative01.json)
binds both original digests and the exact edited derivatives across rebuild,
edit, save and fresh reopen, with controls across six processes.

This demonstrates two bounded families through the research adapter.
It adds no SDK publication rights and provides no evidence for other inputs.
