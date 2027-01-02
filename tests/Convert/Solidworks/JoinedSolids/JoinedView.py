from pytest import approx as NearValue

from interchange.brep.Topology.BrepModel import BrepModel
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp
from interchange.Enums.EnumUnits import UnitSystem
from interchange.Enums.EnumValues import ValueKind
from interchange.Features.FeatureBody import DesignBody
from interchange.Features.FeatureExtrude import ExtrudeEnd, ExtrudeFeature
from interchange.geometry.Models.GeometryCurves import LineGeometry
from interchange.geometry.Models.Sketch import Sketch
from tests.Convert.Solidworks.Core.SolidworksLocalBodyTests import (
    RingMeasures,
    RingPoints,
    ShellMeasures,
)
from tests.Convert.Solidworks.JoinedBoss.MakeJoinedDoc import KStockBounds

# the offset corners expose a profile incorrectly recentered on the common plane
KPlate: KStockBounds = (-17.5, 6.25, 30.5, 29.75, 6.37)

# moving the upper footprint off both centre lines makes both lateral moments observable
KRaised: KStockBounds = (-6.75, 8.5, 9.25, 21.75, 16.125)


# checking the directed loop in display units guards against native metre coordinates leaking into either sketch
def AssertProfile(Profile: Sketch, Bounds: KStockBounds) -> None:
    LeftEdge, Bottom, Right, Upper, _ = Bounds
    Corners = ((LeftEdge, Bottom), (Right, Bottom), (Right, Upper), (LeftEdge, Upper))
    assert Profile.closed_profile_entity_ids == (
        tuple(Entity.id for Entity in Profile.entities),
    )
    assert (
        tuple(RuleValue.kind for RuleValue in Profile.constraints)
        == ("horizontal", "vertical") * 2
    )
    for Entity, Start, Finish in zip(
        Profile.entities, Corners, Corners[1:] + Corners[:1], strict=True
    ):
        Segment = Entity.geometry
        assert isinstance(Segment, LineGeometry)
        assert (Segment.start.x, Segment.start.y) == NearValue(Start, rel=1e-12)
        assert (Segment.end.x, Segment.end.y) == NearValue(Finish, rel=1e-12)


# the two identically named dimensions must keep independent owners and exact native depths
def AssertHistory(Document: CadDocument, PlateDepth: float) -> None:
    assert Document.units is UnitSystem.KMillimeter
    Plate, Raised = Document.feature_timeline
    assert (Plate.name, Raised.name) == ("PlateBoss", "SeedBoss")
    assert (Plate.operation, Raised.operation) == (BooleanOp.KCreate, BooleanOp.KJoin)
    assert not Plate.input_feature_ids and Raised.input_feature_ids == (Plate.id,)
    (Result,) = Document.bodies
    assert (Result.name, Result.final_feature_id) == (Raised.name, Raised.id)
    (Datum,) = Document.support_planes
    assert Datum.name == "Front Plane"
    assert Document.parameters[0].id != Document.parameters[1].id
    for Owner, Driver, Profile, Depth, Bounds in zip(
        Document.feature_timeline,
        Document.parameters,
        Document.sketches,
        (PlateDepth, KRaised[4] * 0.001),
        (KPlate, KRaised),
        strict=True,
    ):
        assert Owner.sketch_id == Profile.id and Profile.support_plane_id == Datum.id
        assert Owner.parameter_ids == (Driver.id,) and Driver.owner_id == Owner.id
        assert Driver.name == "D1" and Driver.value.kind is ValueKind.KLength
        assert (Driver.value.value, Driver.value.unit) == (Depth, "m")
        assert isinstance(Owner.definition, ExtrudeFeature)
        assert Owner.definition.length == Driver.value
        assert (
            Owner.definition.end_condition == ExtrudeEnd.KBlind
            and not Owner.definition.reversed
        )
        AssertProfile(Profile, Bounds)


# the opening subtracts area even though the unsigned loop sum adds it
def AssertShell(Model: BrepModel, Owner: DesignBody) -> None:
    (Result,) = Model.bodies
    assert Result.design_body_id == Owner.id
    (Boundary,) = Model.shells
    (Region,) = Model.regions
    assert Boundary.closed and Region.solid
    assert (len(Model.vertices), len(Model.edges), len(Model.faces)) == (16, 24, 11)
    assert (len(Model.loops), len(Model.coedges)) == (12, 48)
    (Opening,) = (RingValue for RingValue in Model.loops if not RingValue.outer)
    (Shoulder,) = (Surface for Surface in Model.faces if len(Surface.loop_ids) == 2)
    assert Opening.id in Shoulder.loop_ids
    assert {(Usage.edge_id, Usage.reversed) for Usage in Model.coedges} == {
        (Segment.id, Reverse) for Segment in Model.edges for Reverse in (False, True)
    }
    Volume, Unsigned, Center = ShellMeasures(Model)
    _, Aperture, _ = RingMeasures(RingPoints(Model, Opening))
    assert Owner.topology.volume == NearValue(Volume, rel=1e-12)
    assert Owner.topology.surface_area == NearValue(Unsigned - 2 * Aperture, rel=1e-12)
    assert Owner.attributes["solidworks.body_centroid_mm"] == NearValue(
        Center, rel=1e-12
    )


# only the protruding height adds material and its roof replaces the same area lost from the plate
def AssertMeasures(Result: DesignBody) -> None:
    LeftEdge, Bottom, Right, Upper, Depth = KPlate
    Start, Lower, Finish, North, Height = KRaised
    Width, SpanY = Right - LeftEdge, Upper - Bottom
    Across, Upward, RiseValue = Finish - Start, North - Lower, Height - Depth
    PlateVolume = Width * SpanY * Depth
    ExtraVolume = Across * Upward * RiseValue
    Volume = PlateVolume + ExtraVolume
    Surface = 2 * (
        Width * SpanY + (Width + SpanY) * Depth + (Across + Upward) * RiseValue
    )
    Center = tuple(
        (First * PlateVolume + Second * ExtraVolume) / (2 * Volume)
        for First, Second in zip(
            (LeftEdge + Right, Bottom + Upper, Depth),
            (Start + Finish, Lower + North, Depth + Height),
            strict=True,
        )
    )
    Summary = Result.topology
    assert Summary.solid_count == Summary.shell_count == 1
    assert (Summary.vertex_count, Summary.edge_count, Summary.face_count) == (
        16,
        24,
        11,
    )
    assert Summary.volume == NearValue(Volume, rel=1e-12)
    assert Summary.surface_area == NearValue(Surface, rel=1e-12)
    assert Result.attributes["solidworks.body_centroid_mm"] == NearValue(
        Center, rel=1e-12
    )
    Bounds = Summary.bounding_box
    assert Bounds is not None
    Minimum, Maximum = Bounds.minimum, Bounds.maximum
    assert (Minimum.x, Minimum.y, Minimum.z) == NearValue(
        (LeftEdge, Bottom, 0), rel=1e-12
    )
    assert (Maximum.x, Maximum.y, Maximum.z) == NearValue(
        (Right, Upper, Height), rel=1e-12
    )
