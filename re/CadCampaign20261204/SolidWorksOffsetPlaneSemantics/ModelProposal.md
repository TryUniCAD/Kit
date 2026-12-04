# Proposed neutral model and integration boundary

This proposal is incomplete pending actual typed graph closure and parent review. No listed production path has been edited for this task.

## Dedicated single-control definition

Prefer a dedicated `OffsetPlane(FeatureDef)` carrying `SupportPlaneId`, `ReferencePlaneId` and `OffsetParameterId`. It must not inherit the static legacy `ReferencePlaneFeature` or the two-control `BoundDatum`. The latter requires a second, distinct, zero inactive offset; the current SOLIDWORKS observation does not supply that control.

The definition references the actual parent support plane rather than storing a captured zero frame. Its current transform is derived from the parent frame and the live offset parameter. A document validator requires a reference feature, an exact owned driving length control, the selected distinct support and reference plane identities, and matching `SupportPlane.offset_parameter_id`. It compares the complete derived origin and axes with the current support frame.

The sign/reversal domain is not yet source-qualified. The API recipe passes an absolute distance plus a flip constraint for negative offsets. Do not model a reversed construction by silently negating the control, by choosing a sign from the current frame, or by treating a saved scalar as signed before its actual source flags are understood. An explicit reversal field is added only if the matching source grammar and owner chain prove it is authored state. Initially unproven branches must refuse.

## Frame units and inverse placement

The newly closed source graph stores lengths in metres. In all three positive controls, `geometry.root.z` is +0.015/+0.018/+0.015 m, while `geometry.f20.f68` is -0.015/-0.018/-0.015 m. The public support-plane origin and native report are +15/+18/+15 mm. These are different frame roles, not contradictory offsets.

Reuse existing `Archive/Construction/Geometry/FrameXform.py` for the inverse world-to-plane placement check. Derive a world frame from the actual parent and the source-owned live control; validate the source root, normal and complete `f20` transform against that derived frame. This must preserve axes and rigid-transform guards. Do not copy the negative translation into the neutral origin or determine an authored sign by comparing numbers.

Choose one unit domain for each calculation. Source `PlaneFrame` and live scalar values are in metres; neutral `SupportPlane.transform` and evaluated neutral distance are in millimetres. Convert exactly once at the boundary, and compare `FrameXform` with source-native metre fields. The eventual neutral validator must independently derive the current support frame from its live parameter and actual parent.

## Tentative paths, subject to owner proof

New neutral paths:

- `src/interchange/Features/FeatureOffsetPlane.py`: dedicated definition and identity validation
- `src/interchange/Features/OffsetPlaneValues.py`: exact live owner/unit/role evaluation and parent-frame derivation
- `src/interchange/document/Validation/OffsetPlaneValidate.py`: complete support-frame/link validation

New source semantic paths, with names and declaration splitting finalized after the graph exists:

- `src/convert/adapters/solidworks/Core/Planes/OffsetPlaneSource.py`: actual typed nodes and aliases
- `src/convert/adapters/solidworks/Core/Planes/ReadOffsetPlane.py`: complete source/parent/display/handle/dimension/parameter ownership proof
- `src/convert/adapters/solidworks/Core/Planes/ProjectOffsetPlane.py`: atomic parameter/definition/support-frame replacement; unchanged document for unrelated cases

Minimal shared integration would be definition registration in `src/interchange/__init__.py`, a definition validation branch in `src/interchange/document/Validation/DocumentDefValidate.py`, and one final projection import/call in `src/convert/adapters/solidworks/Core/Adapter.py`. The direct FreeCAD writer also needs a narrow new-definition branch in `src/convert/adapters/freecad/Adapter.py::IsFeatureNeeded`. It currently excludes reference features with native type `plane` or `sketch` before accounting for their definition. The proposed branch must require transfer of an `OffsetPlane`, causing the unsupported writer to refuse; it must leave the existing static-reference policy unchanged. No FreeCAD feature-writing support is proposed.

The `Planes` literal-name association must not be broadened into a name heuristic. A source-proven projection can replace only the selected proven binding.

A failed selected offset proof must retain an explicit unresolved/native definition and source payload, with a specific diagnostic. It must not present the old static offset definition as a successful live binding. Unrelated features and planes retain their ordinary behavior.

The missing source grammar is a separate prerequisite. Its exact production paths and legal branch domains cannot be named responsibly from the current class-only refusal. First recover the matching serializer and necessary inherited fields, then propose precise layout/schema changes. No ordinary extrusion, thin, global role, writer or native-acceptance change belongs here.

## Required validation

Use original PC-only A/E/B hashes and the independent native measurements. Read both public geometry modes, repeat deterministically and round-trip complete documents. Compare the actual live control, owner/reference chain, construction flags, origin and axes. The existing 15→18→15 native edit is an observation; held-out offsets, axes, sign/reversal and independent construction controls remain open.

Reject contradictory source parent, dimension/parameter owner, scalar role, selected slot, missing alias, duplicate control and mismatched current frame. Whole-document neutral integration must reject unowned controls and invalid frames, and demonstrate that changing the live parameter changes the derived plane. Existing ordinary documents must remain byte-identical. Writers must refuse the dedicated definition before output, including after metadata removal. No local semantic result sets native qualification or completes the feature.
