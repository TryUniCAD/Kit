# Checked top-face offset projection

The bounded decoder projects a positive planar top-face offset after an XY rectangular sketch and one untapered extrusion. The [seed sketch](../../Ci/Testing/Refusals/OffsetHoleDiagnostics.md) requires one coincidence and two driving dimensions. `FaceOffset` retains the source body, a resolved face selection and the live distance parameter. The selection records the predecessor feature and journal state. The preceding extrusion and modifying offset both identify the same design body.

`ProjectOffset` checks complete feature ordering, reciprocal parameter bindings, compute dependencies, selected component/body ownership, the bounded face recipe and its complete perimeter. The final body is derived from the source sketch, extrusion height and offset distance. Its topology, physical face and edge names, mass cache and inertia must agree with the saved current journal. All four snapshot roles are checked separately: historical selected face, extrusion tool, selected region and sketch sheet. Graphics, configuration ownership, source plane caches and API attributes retain their existing checks.

The public SDK and `kit decode` dispatch this profile through `ProjectVendor` to the checked offset reader. The exposed baseline projects three features and one solid with volume 9600 mm³, area 3040 mm² and bounds from `(0,0,0)` to `(40,20,12)` mm. The edited source retains an unexplained two-byte ACT tail and is refused. Unsupported history, geometry, distance branches and contradictory ownership also fail explicitly.

The task [register](../../../../re/CadOffsetFaceStrict20261205/Register.json) and evidence retain exact inputs, source hashes and executed checks. This is read-only decoding implementation evidence. Unused same-family controls, full API-family qualification and native output acceptance remain open. No native CAD application was called and no writer is enabled.

The original forge snapshot retained the same records in compact form. For that historical snapshot, [the normalization receipt](../../../../re/CadOffsetFaceStrict20261205/PlanningSnapshotReceipt.json) verifies identical JSON values.

The selected face must have exactly one cache. [Empty or multiple cache lists](../../../Gotchas/Conversion/Fusion/Geometry/Offsets/EmptyOffsetCacheNeedsCardinalityCheck.md) produce a controlled public SDK refusal; real framed source mutations verify this boundary.
