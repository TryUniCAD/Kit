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

## Accepted prerequisite integration

PR #495 now builds on merged PR #492 at main `772135f9e9e0a6d6eea59b3b7bd8a6bd536f12c2`.
The repair preserves original chamfer head `f2c3fd207380d74aaa493b1a40e7531af94c172f` and main as separate merge parents.
The original chamfer-only delta contains 34 paths; accepted prerequisite code and documentation remain supplied by main.
The shared configuration keeps the explicit parameter-map guard, reused program lookup and exact finite numeric identity from the [fillet validation repair](FilletValidationContracts.md).
Chamfer uses those same checks without adding numeric tolerance or restoring redundant null conditions.
Frame-flip checks remain short-circuited for both written edge programs, and accepted fillet interface conversions remain intact.
Planning outputs are regenerated from both owning task records.

The historical 94 process checks and source0309 native observations remain bound to their recorded revisions.
This integration runs no native application or unit test and claims no new native acceptance.
Fresh current-head CI, configured approval and merge-queue acceptance remain required.

The [integrated-head C# scan](https://github.com/TryUniCAD/Kit/actions/runs/47565366274/job/145816011286) reported three casts between unknown types in `ChamferProgram.cs`.
[Artifact 15952226072](https://github.com/TryUniCAD/Kit/actions/runs/47565366274/artifacts/15952226072) retains the original SARIF and classifications.
The required part, selection-manager and entity interface conversions now take explicitly declared `System.Object` values, matching the accepted fillet boundary.
The casts, semantic edge choice and native API calls remain intact; no query, classification or gate is changed.
The [existing interop extraction gotcha](../../../Gotchas/Research/Authoring/UnknownFilletInteropTypes.md) explains why removing required native casts would be incorrect.
Fresh C# analysis and queue process coverage remain required for this repair.
