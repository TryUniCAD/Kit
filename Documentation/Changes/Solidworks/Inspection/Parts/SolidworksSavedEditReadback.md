# Read saved blind prisms across manager metadata layouts

Task `SavedEditReaderRepair` repairs the reader failure found in [PR #463](https://github.com/TryUniCAD/Kit/pull/463).
Stephen316 / Codex `/root` owns this bounded repair.
It depends on the existing typed blind-boss reader and complete saved-prism boundary validation.

## Behavior

SOLIDWORKS can omit the kernel `BODY_MATCH` attribute from a saved blind prism with either manager metadata layout.
The reader previously allowed that absence only when `cmgr_f658` was zero and extra resolved metadata was absent.
Other valid saves raised `KeyError` and returned the earlier incomplete model.
That fallback rounded exact dimensions and lost typed sketch and body projection.

The reader now checks the attribute when present and otherwise requires positive equal archive match words.
It retains the existing atom ID, producer, last modifier, complete source grammar, output membership, history, owned face roster and full directed prism boundary checks.
A different or stale saved shell remains unbound.
The existing public SDK and CLI commands require no new option.

## Evidence and limits

The [source and verification record](../../../../../re/solidworks/measurements/2026/SavedEditRepair/README.md) records the exact source anchors and replay procedure.
The original campaign's 80 initial and saved-edit comparisons now pass against their retained native measurements.
All 20 deliberate different-partition substitutions remain unbound.
Fresh licensed verification passes all 24 cases, including all 20 formerly failing saves and four newly native-built held-out controls. All 24 driving edits, saves and fresh reopens pass, with six healthy before/after control pairs. Two public CLI decode/comparison pairs also pass.
The first long native batch stopped after 19 passing cases when Windows reused an earlier process identifier.
Both controls remained healthy; the incomplete batch is retained separately.
The runner now uses four models per independently bracketed batch with the existing fresh-process guard enabled.
See [process identifier reuse](../../../../Gotchas/Research/Workers/Verification/WindowsProcessIdsCanRepeat.md).
The suite adds two saved-file CLI comparisons and two stale-partition SDK regressions through its existing planner and shards.

The supported family remains a single complete planar line-loop blind prism.
No writer, runtime dependency, measurement tolerance, comparator or publication flag changes.
Broader conversion and feature qualification remain separate requirements.
See [manager metadata and saved body identity](../../../../Gotchas/Conversion/Solidworks/SavedPrismMatchMetadata.md).
