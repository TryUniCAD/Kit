# Parallel line distances

SW-AUTO-PIPELINE extends the SDK in #704. Use the pinned part reader
and inspect sketch distance references. For short driving line pairs the
reader checks the stream class, table boundaries, handles and offsets,
then compares the saved distance with both signed endpoint separations.
References retain native order. Existing profile measures keep their
separate fallback. This rule does not cover arbitrary angular or axis
dimensions. See [line slots](../../../../Gotchas/Research/Offline/ParallelLineSlots.md).

[Replay evidence](../../../../../re/automation/Acceptance/RadialSource/ParallelDistances.json)
compares 3,214 constraints across 58 parts. Only references changed.
37 empty pairs acquired lines, two pairs were corrected and six unsupported
pairs cleared. All 39 measured pairs matched an independent complex-plane
calculation. Five mutations failed to bind and swapping slots reversed the
pair. The process test checked the exhaust manifold. Its paired run kept
372 unresolved findings and exit 3. Native qualification remains open.
