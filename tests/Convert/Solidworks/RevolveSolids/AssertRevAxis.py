from pytest import approx as Approx

from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
from interchange.Enums.EnumValues import ParameterRole, ValueKind
from interchange.Features.FeatureAngleRev import AngularRevolve
from interchange.document.Models.DocumentModel import CadDocument
from interchange.geometry.Models.GeometryCurves import LineGeometry
from interchange.geometry.Models.Sketch import Sketch


# each contour line must own its actual unary relation while the selected construction axis remains separate
def AssertRevLines(Profile: Sketch, AxisId: str) -> None:
    (Contour,) = Profile.closed_profile_entity_ids
    (AxisLine,) = (
        LineValue for LineValue in Profile.entities if LineValue.construction
    )
    assert AxisLine.id == AxisId and AxisId not in Contour and not AxisLine.fixed
    assert len(Profile.entities) == 5
    assert len(Contour) == len(Profile.constraints) == 4
    Relations: dict[str, str] = {}
    for Relation in Profile.constraints:
        (Reference,) = Relation.references
        assert Relation.driving and not Relation.suppressed
        Relations[Reference.entity_id] = Relation.kind
    assert set(Relations) == set(Contour)
    for Entity in Profile.entities:
        Curve = Entity.geometry
        assert isinstance(Curve, LineGeometry)
        if not Entity.construction:
            Expected = "horizontal" if Curve.start.y == Curve.end.y else "vertical"
            assert Relations[Entity.id] == Expected


# angular magnitude alone cannot distinguish the two axis senses or identify the consumed sketch
def AssertRevAxis(Document: CadDocument, Source: CadDocument, Radians: float) -> None:
    (Owner,) = (
        StepValue
        for StepValue in Document.feature_timeline
        if StepValue.kind == FeatureKind.KRevolution
    )
    Actual = Owner.definition
    Expected = Source.feature_timeline[0].definition
    assert isinstance(Actual, AngularRevolve) and isinstance(Expected, AngularRevolve)
    assert Document.bodies[0].final_feature_id == Owner.id
    assert Owner.operation == BooleanOp.KCreate
    assert Actual.SideMode == "one_sided" and Actual.AgainstParameterId is None
    assert Actual.AxisDirection == Expected.AxisDirection
    Origin, Start = Actual.AxisOrigin, Expected.AxisOrigin
    assert (Origin.x, Origin.y, Origin.z) == Approx(
        (Start.x, Start.y, Start.z), abs=1e-10
    )
    assert Owner.parameter_ids == (Actual.AlongParameterId,)
    (Driver,) = (
        Value for Value in Document.parameters if Value.id == Actual.AlongParameterId
    )
    assert Driver.owner_id == Owner.id and Driver.role == ParameterRole.KDriving
    assert Driver.value.kind == ValueKind.KAngle and Driver.value.unit == "rad"
    assert Driver.value.value == Approx(Radians, abs=1e-12)
    assert Owner.selection_ids == (Actual.AxisSelectionId,)
    (Choice,) = (
        Entry for Entry in Document.selections if Entry.id == Actual.AxisSelectionId
    )
    Parent, Selected = Choice.path
    assert (Parent.entity_kind, Parent.entity_id) == ("sketch", Owner.sketch_id)
    assert Selected.entity_kind == "sketch_entity"
    (Profile,) = (
        SketchValue
        for SketchValue in Document.sketches
        if SketchValue.id == Owner.sketch_id
    )
    AssertRevLines(Profile, Selected.entity_id)
    (Plane,) = (
        Value
        for Value in Document.support_planes
        if Value.id == Profile.support_plane_id
    )
    assert Plane.transform == Source.support_planes[0].transform
    (ProfileStep,) = (
        Entry
        for Entry in Document.feature_timeline
        if Entry.id in Owner.input_feature_ids
    )
    assert ProfileStep.sketch_id == Profile.id
    assert ProfileStep.input_feature_ids == (Plane.id.replace(":plane:", ":feature:"),)
