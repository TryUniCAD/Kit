# Thin line relation handle differs from native ID

## Expectation

The first field of a local line-relation handle was used as the line's native ID.

## Actual behavior

In 40 admitted generation-19000 thin extrusion files, the fully framed inline profile has one line with member index 1 and native ID 1. Its horizontal relation names a handle with fields `(0, -1, 0)`. Existing `Sketch/Geometry.py::BindRelations` looks up native ID 0 and fails. The complete configuration map, system/origin records and actual sketch member records parse before that binding. The typed line length matches the independently reopened API in every file.

The zero field is consistent with the line's zero-based roster position. An existing rectangle control has a flagged leading member at slot 0, so its four perimeter native IDs 1–4 happen to equal roster slots 1–4; its separate saved member-index order differs. That is a candidate interpretation, not a proven general handle rule. It must not be fixed by silently dropping the relation, choosing a nearest ID or fabricating a horizontal constraint.

## Required handling

Qualify the handle domain through the matching-build loader and real archive compatibility before repairing binding. Preserve the source member/native identities, exact sketch owner and relation flags, and reject contradictions. A successful binding alone does not qualify the remaining open-profile contour, thin-wall specification, body producer or neutral parametric intent.

[Source-bound evidence and repair contract](../../../../../re/CadCampaign20261204/SolidWorksThinSemantics/README.md)
