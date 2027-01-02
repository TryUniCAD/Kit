from dataclasses import replace as ReplaceValue

from convert.api.PreviewSlot import PreviewSlot, StraightSlot
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
from interchange.Enums.EnumUnits import UnitSystem
from interchange.Enums.EnumValues import ParameterRole, ValueKind
from interchange.Features.FeatureExtrude import ExtrudeEnd, ExtrudeFeature
from interchange.geometry.Models.Transform import Transform
from interchange.Records.RecordParameter import ParameterValue


# ownership and units distinguish the independent sketch controls from the depth of the blind boss
def AssertDrivers(Document: CadDocument, Design: StraightSlot) -> None:
    (Profile,) = Document.sketches
    (Owner,) = Document.feature_timeline
    Names = ("StartX", "StartY", "Width", "Length", "Heading", "LengthMode", "D1")
    DriverIds = tuple("slot/parameter/" + Label for Label in Names)
    assert (
        Profile.parameter_ids == DriverIds[:-1]
        and Owner.parameter_ids == DriverIds[-1:]
    )
    Drivers = Document.parameters
    assert tuple(Entry.id for Entry in Drivers) == DriverIds
    assert tuple(Entry.name for Entry in Drivers) == Names
    assert all(Entry.role == ParameterRole.KDriving for Entry in Drivers)
    assert all(Entry.owner_id == Profile.id for Entry in Drivers[:-1])
    assert Drivers[-1].owner_id == Owner.id
    assert tuple(Entry.value for Entry in Drivers) == (
        ParameterValue(Design.StartCenter.x, ValueKind.KLength, "mm"),
        ParameterValue(Design.StartCenter.y, ValueKind.KLength, "mm"),
        ParameterValue(Design.Width, ValueKind.KLength, "mm"),
        ParameterValue(Design.Length, ValueKind.KLength, "mm"),
        ParameterValue(Design.Heading, ValueKind.KAngle, "rad"),
        ParameterValue(Design.LengthMode, ValueKind.KString),
        ParameterValue(Design.Depth, ValueKind.KLength, "mm"),
    )
    Feature = Owner.definition
    assert (
        isinstance(Feature, ExtrudeFeature)
        and Feature.end_condition == ExtrudeEnd.KBlind
    )
    assert Feature.length == Drivers[-1].value and not Feature.reversed


# a model with the right volume can still lose the independent sketch controls or drive the wrong feature
def AssertSlotGraph(
    Document: CadDocument, Design: StraightSlot, Geometry: bool
) -> None:
    Document.assert_valid()
    assert Document.units == UnitSystem.KMillimeter
    assert Document.metadata["name"] == "Straight Slot"
    (Config,) = Document.configurations
    assert (
        Config.active and Config.name == "Default" and Config.id == "slot/configuration"
    )
    (Plane,) = Document.support_planes
    assert Plane.id == "slot/plane" and Plane.name == "Front Plane"
    assert Plane.transform == Transform()
    (Profile,) = Document.sketches
    (Owner,) = Document.feature_timeline
    (Solid,) = Document.bodies
    assert Solid.id == "slot/body" and Solid.final_feature_id == Owner.id == "slot/boss"
    assert Owner.OutputBodyIds == (Solid.id,)
    assert Profile.id == Owner.sketch_id == "slot/sketch"
    assert Profile.support_plane_id == Plane.id
    assert Owner.order == 0 and Owner.kind == FeatureKind.KExtrusion
    assert Owner.operation == BooleanOp.KCreate and not Owner.suppressed
    AssertDrivers(Document, Design)
    Expected = PreviewSlot(Design)
    assert Profile == ReplaceValue(
        Expected.Profile, parameter_ids=Profile.parameter_ids
    )
    assert Solid.topology == Expected.Topology
    Center = Expected.Centroid
    assert Solid.attributes["solidworks.body_centroid_mm"] == (
        Center.x,
        Center.y,
        Center.z,
    )
    assert Document.brep == (Expected.Model if Geometry else None)
