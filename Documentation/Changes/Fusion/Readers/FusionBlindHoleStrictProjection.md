# Strict projection for the bounded Fusion blind hole

The new projector checks the recorded simple blind hole before it supplies a current neutral solid.
The profile uses one historical planar support, one nonassociative point and a flat tip.
The drilling direction opposes the selected positive Z support normal.

## Behavior

The projector retains all three history features, the actual sketch relations, nine parameters and three historical selections.
The hole controls retain their expressions, units, owners and direct user-parameter dependencies.
The current result binds to the same body selected from the predecessor state.

The body reader checks reciprocal topology and every line, circle, plane and cylinder carrier.
It checks all stock perimeters and both hole cap stations against the authored controls.
Volume, area, centroid and origin-based inertia are independently derived before comparison with the native caches.

All six snapshot roles must have distinct, complete record ownership.
These roles are the hole tool, two selected support faces, stock tool, profile sheet and sketch sheet.
Their union must cover every snapshot record except the ASM header.
The projector checks their passive identifiers, selected scopes, geometry and original sketch labels.
Current face names must derive from the source stock or the actual hole tool.

## Integration

`ProjectHole` is a new bounded projector under `src/convert/adapters/Fusion/Native/Holes/`.
The root integration adds its strict dispatcher entry and the shared output-lineage contract repair.
The child branch leaves those two shared files unchanged.
[The integration record](../../../../re/CadHoleStrict20261205/IntegrationEdits.json) records the exact proposed edits and original source hashes.

A current output requires exactly one identifier matching the historical body's explicit `result_body_id`.
The strict projector supplies this identity after all source, body and auxiliary checks pass.
The existing partial reader does not supply it.
An invented output on a partial hole remains an error.

## Verification

The copied SDK with the two recorded integration edits strictly reads the existing baseline.
It produces one solid, three history features, ten vertices, fourteen edges, eight faces and ten loops.
Its volume is 7858.628330588459 mm³ and its area is 2894.2477796076937 mm².
The bounds are [0, 0, 0] to [40, 20, 10] mm.
These measurements agree with the previously recorded native observations.

The two independently saved diameter and depth edits still fail strict decoding because their ACT tails remain unexplained.
New real-archive checks cover each snapshot role, native branch and selection contradictions, exact output lineage and executable decoding.
[The replay evidence](../../../../re/CadHoleStrict20261205/README.md) records exact sources, decoded data, verification and remaining acceptance stages.

## Limits

This work does not qualify every hole option, a vendor version matrix or native writing.
The controls were already exposed to research.
Unused same-family holdouts and new native acceptance are absent.
The feature family remains In Progress.
The document stays read-only and the native writer continues to refuse it.
The [CAD success criteria](../../../Reference/Operations/CadSuccessCriteria.md) remain unchanged.

The combined archive, SDK, CLI and existing partial-intent slice passed 55 cases in 18.16 seconds.
Mypy and Python steering passed for all 36 new Python files.
Pyright reported zero errors and zero warnings with the pinned Python environment.
The local `pnpm` executable was unavailable; Markdown formatting remains assigned to root.

## Ownership review repairs

The cache serializer, component cache collection and passive generator now require complete reciprocal ownership.
Each selected face root also requires a reciprocal body, lump and shell chain with identity placement.
The final body must retain the physical handle selected by the serializer and predecessor.
These checks reject framed contradictions that previously passed because local geometry and aggregate measurements remained consistent.
[The ownership gotcha](../../../Gotchas/Conversion/Fusion/Geometry/Holes/HoleCacheClosureNeedsReciprocalOwners.md) records the failed assumption and public archive checks.
