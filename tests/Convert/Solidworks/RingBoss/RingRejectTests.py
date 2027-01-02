from dataclasses import replace as ReplaceValue
from io import BytesIO
from math import nextafter as NextFloat

from pytest import mark as TestMark, raises as ExpectError

from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Core.Preparation.Ring.PrepareRing import PrepareRing
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp
from interchange.Enums.EnumUnits import UnitSystem
from interchange.Enums.EnumValues import ParameterRole
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.geometry.Models.GeometryCurves import CircleGeometry
from interchange.geometry.Models.Selection import Selection
from interchange.geometry.Models.Sketch import ConstraintRef
from interchange.geometry.Models.VectorSpace import SpaceVector
from interchange.Records.RecordParameter import Expression
from interchange.Records.RecordProvenance import Provenance
from tests.Convert.Solidworks.RingBoss.MakeRingDoc import MakeRingDoc


# a valid destination isolates design refusals and must remain empty on every failed preparation
def RefuseRing(
    Model: CadDocument, *, MergeRequest: bool = True, Reason: str | None = None
) -> None:
    Target = BytesIO()
    Settings = WriteOptions(
        values={"final_destination": r"C:\KitSdkCandidates\Ring.SLDPRT"}
    )
    with ExpectError(ValueError, match=Reason):
        _ = PrepareRing(Model, Target, 1795164617, Settings, MergeRequest=MergeRequest)
    assert Target.getvalue() == b""


# the material region needs two distinct ordered radii even after translation into native sketch space
@TestMark.parametrize(
    ("Center", "Inner", "Outer", "Depth"),
    (
        ((2.0, -3.0), 0.0, 9.0, 8.0),
        ((2.0, -3.0), 9.0, 9.0, 8.0),
        ((2.0, -3.0), 10.0, 9.0, 8.0),
        ((2.0, -3.0), 4.0, 9.0, 0.0),
        ((2.0, -3.0), 4.0, float("inf"), 8.0),
        ((1000.0, 0.0), 4.0, NextFloat(4.0, 5.0), 8.0),
    ),
)
def TestRingRadii(
    Center: tuple[float, float], Inner: float, Outer: float, Depth: float
) -> None:
    RefuseRing(MakeRingDoc(Center, Inner, Outer, Depth))


# distinct native seams can conceal collapsed millimetre geometry after translation
@TestMark.parametrize(
    ("Center", "Inner", "Outer"),
    (
        ((2.0, -3.0), 3.0, NextFloat(3.0, 4.0)),
        ((0.0, 2.0**60), 4.0, 9.0),
        ((0.0, 2.0**57), 4.0, 9.0),
        ((0.0, -(2.0**57)), 4.0, 9.0),
    ),
)
def TestRingBounds(Center: tuple[float, float], Inner: float, Outer: float) -> None:
    Model = MakeRingDoc(Center, Inner, Outer)
    assert Model.validate() == ()
    RefuseRing(Model, Reason="seams and bounds must remain distinct in millimetres")


# sharing coordinates cannot replace a fixed construction point owned by both circles
def TestRingCenter() -> None:
    Model = MakeRingDoc()
    (Profile,) = Model.sketches
    Point, Inner, Outer = Profile.entities
    Curve = Inner.geometry
    assert isinstance(Curve, CircleGeometry)
    Shift = ReplaceValue(Curve.center, x=NextFloat(Curve.center.x, 3.0))
    for Changed in (
        ReplaceValue(Inner, attributes={}),
        ReplaceValue(
            Inner, attributes={"solidworks.center_sketch_entity_id": Outer.id}
        ),
        ReplaceValue(Inner, geometry=ReplaceValue(Curve, center=Shift)),
        ReplaceValue(Inner, construction=True),
        ReplaceValue(Inner, fixed=True),
    ):
        Invalid = ReplaceValue(Profile, entities=(Point, Changed, Outer))
        RefuseRing(ReplaceValue(Model, sketches=(Invalid,)))
    for Changed in (
        ReplaceValue(Point, fixed=False),
        ReplaceValue(Point, construction=False),
    ):
        Invalid = ReplaceValue(Profile, entities=(Changed, Inner, Outer))
        RefuseRing(ReplaceValue(Model, sketches=(Invalid,)))


# a whole circle radius must stay bound to its own editable dimension inside the declared loops
def TestRingLoops() -> None:
    Model = MakeRingDoc()
    (Profile,) = Model.sketches
    Fixed, Inner, Outer = Profile.constraints
    Loops = Profile.closed_profile_entity_ids
    for Broken in (
        ReplaceValue(Profile, closed_profile_entity_ids=Loops[::-1]),
        ReplaceValue(Profile, closed_profile_entity_ids=Loops[:1]),
        ReplaceValue(Profile, closed_profile_entity_ids=(Loops[0], Loops[0])),
        ReplaceValue(Profile, constraints=(Inner, Outer)),
        ReplaceValue(
            Profile,
            constraints=(
                ReplaceValue(Fixed, references=Inner.references),
                Inner,
                Outer,
            ),
        ),
        ReplaceValue(Profile, parameter_ids=Profile.parameter_ids[:1]),
    ):
        RefuseRing(ReplaceValue(Model, sketches=(Broken,)))
    for Changed in (
        ReplaceValue(Inner, kind="diameter"),
        ReplaceValue(Inner, references=Outer.references),
        ReplaceValue(
            Inner, references=(ConstraintRef(Inner.references[0].entity_id, "center"),)
        ),
        ReplaceValue(Inner, parameter_id=Outer.parameter_id),
        ReplaceValue(Inner, suppressed=True),
        ReplaceValue(Inner, driving=False),
    ):
        Invalid = ReplaceValue(Profile, constraints=(Fixed, Changed, Outer))
        RefuseRing(ReplaceValue(Model, sketches=(Invalid,)))


# numerical equality alone cannot establish independently editable literal radii
def TestRingDrivers() -> None:
    Model = MakeRingDoc(Inner=1.0)
    Outer, Inner, Depth = Model.parameters
    for Changed in (
        ReplaceValue(Inner, name=" outerradius "),
        ReplaceValue(Inner, owner_id=Depth.owner_id),
        ReplaceValue(Inner, role=ParameterRole.KDriven),
        ReplaceValue(Inner, expression=Expression("1 mm")),
        ReplaceValue(Inner, value=ReplaceValue(Inner.value, value=True)),
        ReplaceValue(Inner, value=ReplaceValue(Inner.value, value=NextFloat(1.0, 2.0))),
        ReplaceValue(Inner, value=ReplaceValue(Inner.value, unit="m")),
    ):
        RefuseRing(ReplaceValue(Model, parameters=(Outer, Changed, Depth)))


# a first body still needs its explicit merge request and a single forward blind depth
def TestRingBoss() -> None:
    Model = MakeRingDoc()
    RefuseRing(Model, MergeRequest=False)
    (Feature,) = Model.feature_timeline
    Outer, Inner, Depth = Model.parameters
    EndSpec = Feature.definition
    assert isinstance(EndSpec, ExtrudeFeature)
    for Changed in (
        ReplaceValue(EndSpec, reversed=True),
        ReplaceValue(EndSpec, direction=SpaceVector(0, 0, -1)),
        ReplaceValue(EndSpec, offset=Inner.value),
        ReplaceValue(EndSpec, length=Outer.value),
        ReplaceValue(EndSpec, second_length=Inner.value),
    ):
        Invalid = ReplaceValue(Feature, definition=Changed)
        RefuseRing(ReplaceValue(Model, feature_timeline=(Invalid,)))
    Joined = ReplaceValue(Feature, operation=BooleanOp.KJoin)
    RefuseRing(ReplaceValue(Model, feature_timeline=(Joined,)))
    RefuseRing(
        ReplaceValue(Model, parameters=(Outer, Inner, ReplaceValue(Depth, name="D2")))
    )


# no saved selection or cached shape may silently supply missing authoring intent
def TestRingSource() -> None:
    Model = MakeRingDoc()
    (Feature,) = Model.feature_timeline
    (Profile,) = Model.sketches
    (Datum,) = Model.support_planes
    Moved = ReplaceValue(Datum.transform, origin=SpaceVector(0, 0, 1))
    Region = Selection("selection/region", "Region", ())
    Picked = ReplaceValue(Feature, selection_ids=(Region.id,))
    Saved = ReplaceValue(Profile, provenance=Provenance("solidworks.sldprt"))
    for Invalid in (
        ReplaceValue(
            Model, source=ReplaceValue(Model.source, format_id="solidworks.sldprt")
        ),
        ReplaceValue(Model, units=UnitSystem.KInch),
        ReplaceValue(Model, support_planes=(ReplaceValue(Datum, transform=Moved),)),
        ReplaceValue(Model, sketches=(Saved,)),
        ReplaceValue(Model, selections=(Region,), feature_timeline=(Picked,)),
        ReplaceValue(Model, brep=BrepModel()),
        ReplaceValue(
            Model,
            metadata={**Model.metadata, "kit.research_read_status": "unqualified"},
        ),
    ):
        RefuseRing(Invalid)


# the candidate must not silently switch its native identity or active configuration
def TestRingTarget() -> None:
    Model = MakeRingDoc()
    Target = BytesIO()
    for Settings in (
        WriteOptions(),
        WriteOptions(
            values={"final_destination": r"C:\KitSdkCandidates\Renamed.SLDPRT"}
        ),
        WriteOptions(
            configuration="Inactive",
            values={"final_destination": r"C:\KitSdkCandidates\Ring.SLDPRT"},
        ),
    ):
        with ExpectError(ValueError):
            _ = PrepareRing(Model, Target, 1795164617, Settings, MergeRequest=True)
        assert Target.getvalue() == b""
