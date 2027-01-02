# Compact capsule point indices

**Expectation**. The decoded line and arc records expose the full endpoint fields used while building a sketch.

**Observed**. Looking up `fc8` directly failed on a newly prepared mixed profile. The [resolved layout](../../../../../../src/convert/adapters/solidworks/Archive/Bodies/Layouts/Resolved/SketchFields.py#L812) stores compact endpoint words and conditionally reads expanded indices. The four edges here use only `fc8_s` and `fcc_s`. The two arcs use `fdc_s` for their centres.

**Handling**. Inspect the active compact or expanded branch for the index being decoded. Keep the point array, point creation sequence and per-kind entity arrays distinct. The [observations](../../../../../../re/solidworks/measurements/2026/SharedCapsuleBosses01.json) have boundary order 0 → 1 → 2 → 3 → 0, edge markers 1, 3, 2, 4 and point creation numbers 1, 2, 3, 4, 6, 5. The first arc uses centre slot 5 and the second uses slot 4. A join also needs both handles to agree with the two incident arrays. These examples do not exercise an expanded index.
