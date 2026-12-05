# Bounded angle-distance chamfer authoring

The research recipe compiler adds the written fixed-45-degree edge chamfer on a
40 by 20 by 10 mm block. Distance is its only driving input, provisionally bounded
to .5 through 5 mm. The native builder reuses the validated semantic straight-edge
selector and preserves written seed body/dimension names. Other angles,
orientations, modes and custom selectors are refused before native scheduling.

Creation uses the typed chamfer API with explicit angle-distance mode. Readback
retains actual type, angle, distance, selected edge and flags; edits use selection
access and ModifyDefinition. Independent triangular-prism moments predict volume,
centroid and bounds, including the written 7980-to-7955 mm³ edit. Fillet behavior
and original source427 evidence remain separate and unchanged.

Use explicit cases with qualification mode; see [the scoped contract](../../../../re/automation/Acceptance/CatalogueChamfer/README.md).
The full-source interop compiler passed in 2.96 seconds after correcting a public
method signature. All 94 scoped compiler/refusal/planner/compatibility process
checks passed in 135.69 seconds. Native controls, current-head CI and configured
review remain pending. No native, decoder, discovery or production conversion
acceptance is claimed.

Actual composed source0309 research desktop verification now covers four cases, 16 saved archives and 40 typed witnesses, including side0 distance, fixed45 angle, flip false, semantic edge, seed, independent triangle moments, edit/restore and fresh-owner reopen. Eight planned owned force stops and zero graceful exits are explicit. All four decodes remain unresolved and qualification-only routing remains. See [the complete native evidence](../../../../re/automation/Acceptance/CatalogueChamfer/NativeEvidence.md).
