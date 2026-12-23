# Formatting invalidates planning source hashes

Expected: formatting a source register after building planning views leaves the generated semantic content unchanged.

Observed: the planning manifest hashes the exact source bytes. Normalizing the register line endings after generation changes its SHA-256 without changing the displayed claims. The immediate `Build.py --check` then reports only `Manifest.json` as stale. This occurred while publishing oracle-admission evidence at `0596e40f4`; regeneration after formatting repaired the manifest in `3a03efc4e`.

Workaround: finish source formatting before running the planning builder, then run its freshness check. Do not edit the manifest by hand. Preserve UTF-8 mode as described in [the Windows builder gotcha](PlanningBuilderUtfMode.md).
