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

Pattern generation and independent native edits, rebuilds and fresh
reopens remain unverified. No public SDK boundary changed.
