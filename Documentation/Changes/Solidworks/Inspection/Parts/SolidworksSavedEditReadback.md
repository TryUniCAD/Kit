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
See [manager metadata and saved body identity](../../../../Gotchas/Conversion/Solidworks/Geometry/SavedPrismMatchMetadata.md).

## Conflict repair on 4 December 2026

Integrated main `8c1b6e8c5aee5a0190730d8507cdb34f1739e17b`, preserving both planning histories and the original bounded implementation. Refreshed the live PR inventory and regenerated all planning views from the combined sources. The UTF-8 generation and deterministic freshness check passed. Native project Status, Agent, Runner and delivery were synchronized and read back. No local tests or fresh CAD qualification were run for this planning repair. Current-head remote CI and configured review remain required; merge-group acceptance is deferred pending an administrator merge request.

The first repaired revision exposed the existing 160,000-byte complete-source review limit: its combined planning input exceeded that limit and the real reviewer compatibility process rejected incomplete input. [Complete historical observations](../../../../../re/solidworks/measurements/2026/SavedEditRepair/PlanningHistory.json) now retain the unchanged integration object from main, with an explicit link from the task register. The regenerated source fits the existing limit, including the process fixture serialization. The generator, source limit, compatibility assertions and CI gates are unchanged. Fresh hosted process verification remains required.

## Integration after PR461 merged

Integrated main `d3430fa4d61ada0138ab85e0177536bb576bec3a` after the resident-reader delivery merged. Preserved the current main planning records and this PR's separate bounded scope. Complete earlier observations and conflict dispositions are retained in `re/solidworks/measurements/2026/SavedEditRepair/ConflictRepairs.json`. Regenerated planning views are verified against the combined sources; no fresh native CAD qualification is claimed. Current-head remote CI and configured review remain required.

## Integration after PR463 merged

Integrated main `2fa6359ee45503036edca9e45bc1b53b56ed593f` after the serial campaign merged, preserving its bounded records and this PR's separate scope. `re/solidworks/measurements/2026/SavedEditRepair/ConflictRepairs.json` retains every previous task field, contract, revision, measurement and unresolved requirement. The planning index links that complete record and stays within the unchanged review source limit. Generated views are rebuilt from the combined sources. The implementation and acceptance gates are unchanged; fresh current-head CI and configured review remain required.

## Sequential queue integration

Integrated main `3f01994a50d643e08ce4ff7d1cc607d265cfbd7a` after the catalogue delivery passed native queue acceptance and merged. The saved-edit implementation is unchanged. Current scope ownership, dependencies, contracts, unresolved requirements and source-bound measurements remain preserved. The linked conflict-history record retains complete earlier merged-task records and accepted queue receipts; the planning index replaces redundant integration observations and stale blockers with concise evidence references so the existing review source limit and fixture margin remain satisfied. Both inventories are preserved and refreshed before deterministic regeneration. Current-head CI, configured approval and native queue acceptance remain required. No local tests or new CAD qualification are claimed.
