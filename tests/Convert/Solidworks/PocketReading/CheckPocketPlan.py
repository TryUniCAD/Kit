from pytest import approx as Approx

from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
from interchange.Enums.EnumUnits import UnitSystem
from interchange.Features.FeatureExtrude import ExtrudeEnd, ExtrudeFeature
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.GeometryCurves import CircleGeometry, LineGeometry
from interchange.geometry.Models.Sketch import ConstraintRef, Sketch
from interchange.geometry.Models.Transform import Transform
from interchange.geometry.Models.VectorSpace import SpaceVector
from tests.Convert.Solidworks.OffsetSolids.AssertOffDrive import AssertOffDrive
from tests.Convert.Solidworks.PocketWriting.MakePocketDoc import PocketCase


# a free circle has no hidden drivers while each constrained circle retains its own centre and size
def CheckToolRing(
    Document: CadDocument, Profile: Sketch, Owner: FeatureStep, Model: PocketCase
) -> None:
    (Entity,) = Profile.entities
    Curve = Entity.geometry
    assert isinstance(Curve, CircleGeometry) and not Entity.construction
    assert Profile.closed_profile_entity_ids == ((Entity.id,),)
    assert (Curve.center.x, Curve.center.y, Curve.radius) == Approx(
        (*Model.Center, Model.Radius), abs=1e-10
    )
    assert Profile.parameter_ids == Owner.parameter_ids
    if Model.RadialMode is None:
        assert not Profile.constraints and not Profile.parameter_ids
        return
    assert len(Profile.constraints) == 2
    (Fixed,) = (Entry for Entry in Profile.constraints if Entry.kind == "fixed")
    (Radial,) = (
        Entry for Entry in Profile.constraints if Entry.kind == Model.RadialMode
    )
    assert Fixed.references == (ConstraintRef(Entity.id, "center"),)
    assert Radial.references == (ConstraintRef(Entity.id),)
    assert Radial.driving and not Radial.suppressed
    assert (Radial.parameter_id,) == Profile.parameter_ids
    Length = Model.Radius * (2 if Model.RadialMode == "diameter" else 1)
    AssertOffDrive(Document, Owner, Length)


# the native cut reverses its inward default while both neutral steps advance from the front plane along positive z
def CheckToolDepth(Document: CadDocument, Owner: FeatureStep, Depth: float) -> None:
    Bound = Owner.definition
    assert isinstance(Bound, ExtrudeFeature)
    assert Bound.direction in (None, SpaceVector(0, 0, 1))
    assert Bound.reversed is False and Bound.symmetric is False
    assert Bound.end_condition == ExtrudeEnd.KBlind
    assert Bound.second_length is None and Bound.second_end_condition is None
    assert Bound.length is not None and Bound.length.unit == "mm"
    assert Bound.length.value == Approx(Depth, abs=1e-10)
    AssertOffDrive(Document, Owner, Depth)


# the final body must retain its stock dependency and two ordered profiles despite identical depth labels
def CheckPocketPlan(Document: CadDocument, Model: PocketCase, Depth: float) -> None:
    assert Document.units == UnitSystem.KMillimeter
    Outline, Profile = Document.sketches
    assert (Outline.name, Profile.name) == ("BossProfile", "PocketCircle")
    assert Outline.support_plane_id == Profile.support_plane_id
    (Front,) = (
        Plane
        for Plane in Document.support_planes
        if Plane.id == Profile.support_plane_id
    )
    assert Front.name == "Front Plane" and Front.transform == Transform()
    (Contour,) = Outline.closed_profile_entity_ids
    assert len(Contour) == len(Outline.entities) == 4
    assert set(Contour) == {
        Entry.id
        for Entry in Outline.entities
        if isinstance(Entry.geometry, LineGeometry) and not Entry.construction
    }
    Steps = Document.feature_timeline
    Stock, Cutter = (Entry for Entry in Steps if Entry.kind == FeatureKind.KExtrusion)
    assert (Stock.name, Cutter.name) == ("BaseBoss", "BlindPocket")
    assert (
        Stock.operation == BooleanOp.KCreate
        and Cutter.operation == BooleanOp.KCutOperation
    )
    assert Document.bodies[0].final_feature_id == Cutter.id
    Drawing, Circle = (
        Entry
        for Entry in Steps
        if Entry.sketch_id in (Outline.id, Profile.id)
        and Entry.kind != FeatureKind.KExtrusion
    )
    assert Drawing.order < Stock.order < Circle.order < Cutter.order
    assert Drawing.sketch_id == Outline.id == Stock.sketch_id
    assert Circle.sketch_id == Profile.id == Cutter.sketch_id
    assert Drawing.id in Stock.input_feature_ids
    assert {Stock.id, Circle.id} <= set(Cutter.input_feature_ids)
    assert Stock.parameter_ids != Cutter.parameter_ids
    assert len(Document.parameters) == (2 if Model.RadialMode is None else 3)
    CheckToolDepth(Document, Stock, Model.StockDepth)
    CheckToolDepth(Document, Cutter, Depth)
    CheckToolRing(Document, Profile, Circle, Model)
