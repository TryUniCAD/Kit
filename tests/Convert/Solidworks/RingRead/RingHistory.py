from pytest import approx as NearValue

from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
from interchange.Enums.EnumUnits import UnitSystem
from interchange.Enums.EnumValues import ParameterRole, ValueKind
from interchange.Features.FeatureExtrude import ExtrudeEnd, ExtrudeFeature
from interchange.geometry.Models.GeometryCurves import CircleGeometry, PointGeometry
from interchange.geometry.Models.Sketch import ConstraintRef


# both circles need the same actual fixed point while each whole boundary needs its own literal radius
def AssertRingLoops(
    Document: CadDocument, Center: tuple[float, float], Inner: float, Outer: float
) -> None:
    (Profile,) = Document.sketches
    Entities = {Member.id: Member for Member in Profile.entities}
    assert len(Entities) == len(Profile.entities) == 3
    (Fixed,) = (
        RuleValue for RuleValue in Profile.constraints if RuleValue.kind == "fixed"
    )
    (Reference,) = Fixed.references
    Point = Entities[Reference.entity_id]
    assert not Reference.point and Fixed.parameter_id is None
    assert (
        Point.fixed and Point.construction and isinstance(Point.geometry, PointGeometry)
    )
    Origin = Point.geometry.point
    assert (Origin.x, Origin.y) == NearValue(Center, rel=1e-13)
    assert len(Profile.constraints) == 3 and all(
        RuleValue.driving and not RuleValue.suppressed
        for RuleValue in Profile.constraints
    )
    Drivers = {
        Driver.name: Driver
        for Driver in Document.parameters
        if Driver.owner_id == Profile.id
    }
    assert len(Profile.parameter_ids) == len(Drivers) == 2
    assert set(Profile.parameter_ids) == {Driver.id for Driver in Drivers.values()}
    for (EntityId,), Label, Radius in zip(
        Profile.closed_profile_entity_ids,
        ("InnerRadius", "OuterRadius"),
        (Inner, Outer),
        strict=True,
    ):
        Circle = Entities[EntityId]
        Curve = Circle.geometry
        assert not Circle.fixed and not Circle.construction
        assert Circle.attributes["solidworks.center_sketch_entity_id"] == Point.id
        assert isinstance(Curve, CircleGeometry) and Curve.center == Origin
        assert Curve.radius == NearValue(Radius, rel=1e-13)
        (Relation,) = (
            RuleValue
            for RuleValue in Profile.constraints
            if RuleValue.parameter_id == Drivers[Label].id
        )
        assert Relation.kind == "radius" and Relation.references == (
            ConstraintRef(EntityId),
        )
        assert Drivers[Label].value.value == NearValue(Radius, rel=1e-13)


# display dimensions must remain independently editable on their original owners without requiring a solved body
def AssertHistory(
    Document: CadDocument,
    Center: tuple[float, float],
    Sizes: tuple[float, float, float],
) -> None:
    Inner, Outer, Depth = Sizes
    assert Document.units == UnitSystem.KMillimeter and not Document.selections
    (Datum,) = Document.support_planes
    (Profile,) = Document.sketches
    (Feature,) = Document.feature_timeline
    (Result,) = Document.bodies
    assert Datum.name == "Front Plane" and Profile.support_plane_id == Datum.id
    assert Profile.name == "RingProfile" and Feature.sketch_id == Profile.id
    assert (
        Feature.name == Result.name == "RingBoss"
        and Result.final_feature_id == Feature.id
    )
    assert (
        Feature.kind == FeatureKind.KExtrusion
        and Feature.operation == BooleanOp.KCreate
    )
    assert not Feature.input_feature_ids and not Feature.selection_ids
    assert (
        len(Document.parameters)
        == len({Param.id for Param in Document.parameters})
        == 3
    )
    for Param in Document.parameters:
        assert Param.role == ParameterRole.KDriving and Param.expression is None
        assert Param.value.kind == ValueKind.KLength and Param.value.unit == "mm"
    (Driver,) = (Param for Param in Document.parameters if Param.owner_id == Feature.id)
    assert Driver.name == "D1" and Feature.parameter_ids == (Driver.id,)
    assert Driver.value.value == NearValue(Depth, rel=1e-13)
    EndSpec = Feature.definition
    assert isinstance(EndSpec, ExtrudeFeature) and EndSpec.length == Driver.value
    assert (
        EndSpec.end_condition == ExtrudeEnd.KBlind
        and not EndSpec.reversed
        and not EndSpec.symmetric
    )
    AssertRingLoops(Document, Center, Inner, Outer)
