from dataclasses import replace as ReplaceValue
from io import BytesIO
from math import nextafter as NextFloat

from pytest import mark as TestMark, raises as ExpectError

from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Core.Preparation.Joined.PrepareJoined import (
    PrepareJoined,
)
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.geometry.Models.GeometryCurves import LineGeometry
from interchange.geometry.Models.VectorSpace import SpaceVector
from tests.Convert.Solidworks.JoinedBoss.MakeJoinedDoc import (
    KStockBounds,
    MakeJoinedDoc,
)

# a translated plate admits a raised corner at zero without touching the outer footprint
KBasePlate: KStockBounds = (-14.25, -9.5, 32, 24, 6.25)

# this valid second boss isolates each independent ownership or geometry contrast
KRaisedBoss: KStockBounds = (0, 0, 21.75, 12, 14.5)


# the same active configuration and self locator keep malformed design cases independent of path validation
def RefuseJoined(Model: CadDocument) -> None:
    Settings = WriteOptions(
        values={"final_destination": r"C:\KitSdkCandidates\JoinShift.SLDPRT"}
    )
    Target = BytesIO()
    with ExpectError((TypeError, ValueError)):
        _ = PrepareJoined(Model, Target, 1795164617, Settings)
    assert Target.getvalue() == b""


# overlapping volumes alone cannot qualify a raised boss with exterior touching or buried stock
@TestMark.parametrize(
    "Raised",
    (
        (-14.25, 0, 12, 10, 14),
        (0, 0, 32, 10, 14),
        (0, -9.5, 12, 10, 14),
        (0, 0, 12, 24, 14),
        (34, 0, 50, 10, 14),
        (0, 0, 12, 10, 6.25),
        (0, 0, 12, 10, 4),
        (0, 0, 0.00005, 10, 14),
        (0, 0, 12, 10, float("inf")),
    ),
)
def TestJoinBounds(Raised: KStockBounds) -> None:
    RefuseJoined(MakeJoinedDoc("JoinShift", KBasePlate, Raised))


# the typed join must select the first producer and retain its own profile and blind driver
def TestJoinOwners() -> None:
    Model = MakeJoinedDoc("JoinShift", KBasePlate, KRaisedBoss)
    First, Second = Model.feature_timeline
    EndSpec = Second.definition
    assert isinstance(EndSpec, ExtrudeFeature)
    BaseDrive, JoinDrive = Model.parameters
    for Changed in (
        ReplaceValue(Second, input_feature_ids=()),
        ReplaceValue(Second, operation=BooleanOp.KCreate),
        ReplaceValue(Second, sketch_id=First.sketch_id),
        ReplaceValue(Second, parameter_ids=First.parameter_ids),
        ReplaceValue(Second, suppressed=True),
        ReplaceValue(Second, definition=ReplaceValue(EndSpec, reversed=True)),
        ReplaceValue(Second, definition=ReplaceValue(EndSpec, offset=BaseDrive.value)),
        ReplaceValue(Second, definition=ReplaceValue(EndSpec, length=BaseDrive.value)),
    ):
        RefuseJoined(ReplaceValue(Model, feature_timeline=(First, Changed)))
    for Driver in (
        ReplaceValue(JoinDrive, owner_id=First.id),
        ReplaceValue(JoinDrive, name="D2"),
        ReplaceValue(JoinDrive, value=ReplaceValue(JoinDrive.value, unit="m")),
    ):
        RefuseJoined(ReplaceValue(Model, parameters=(BaseDrive, Driver)))


# boolean depth substitutions compare equal to one yet cannot drive a metric feature
def TestJoinBool() -> None:
    Model = MakeJoinedDoc("JoinShift", (*KBasePlate[:4], 1.0), KRaisedBoss)
    First, Second = Model.feature_timeline
    BaseDrive, JoinDrive = Model.parameters
    EndSpec = First.definition
    assert isinstance(EndSpec, ExtrudeFeature)
    Length = ReplaceValue(BaseDrive.value, value=True)
    Corrupt = ReplaceValue(BaseDrive, value=Length)
    Damaged = ReplaceValue(First, definition=ReplaceValue(EndSpec, length=Length))
    RefuseJoined(ReplaceValue(Model, parameters=(Corrupt, JoinDrive)))
    RefuseJoined(ReplaceValue(Model, feature_timeline=(Damaged, Second)))


# a mismatched endpoint can disappear during scaling or ordinary equality while the lines still disagree
@TestMark.parametrize("Changed", (-0.0, NextFloat(0.0, 1.0)))
def TestJoinGap(Changed: float) -> None:
    Model = MakeJoinedDoc("JoinShift", KBasePlate, KRaisedBoss)
    Outline, Profile = Model.sketches
    First, *Others = Profile.entities
    Curve = First.geometry
    assert isinstance(Curve, LineGeometry) and Curve.start.x == 0
    Corner = ReplaceValue(Curve.start, x=Changed)
    assert Corner.x * 0.001 == 0
    Broken = ReplaceValue(First, geometry=ReplaceValue(Curve, start=Corner))
    Invalid = ReplaceValue(Profile, entities=(Broken, *Others))
    RefuseJoined(ReplaceValue(Model, sketches=(Outline, Invalid)))


# one common plane one final body and four actual line relations per profile are required
def TestJoinScope() -> None:
    Model = MakeJoinedDoc("JoinShift", KBasePlate, KRaisedBoss)
    (Datum,) = Model.support_planes
    Moved = ReplaceValue(Datum.transform, origin=SpaceVector(0, 0, KBasePlate[4]))
    (Result,) = Model.bodies
    Outline, Profile = Model.sketches
    WrongBody = ReplaceValue(Result, final_feature_id=Model.feature_timeline[0].id)
    for Invalid in (
        ReplaceValue(Model, bodies=(WrongBody,)),
        ReplaceValue(Model, support_planes=(ReplaceValue(Datum, transform=Moved),)),
        ReplaceValue(Model, metadata={**Model.metadata, "unmapped": True}),
        ReplaceValue(
            Model, sketches=(Outline, ReplaceValue(Profile, name="right plane"))
        ),
        ReplaceValue(
            Model,
            sketches=(
                Outline,
                ReplaceValue(Profile, constraints=Profile.constraints[:-1]),
            ),
        ),
    ):
        RefuseJoined(Invalid)


# an unnamed stream cannot bypass configuration selection or choose a conflicting native filename
def TestJoinTarget() -> None:
    Model = MakeJoinedDoc("JoinShift", KBasePlate, KRaisedBoss)
    Target = BytesIO()
    for Settings in (
        WriteOptions(),
        WriteOptions(values={"final_destination": r"C:\KitSdkCandidates\Other.SLDPRT"}),
        WriteOptions(
            configuration="Absent",
            values={"final_destination": r"C:\KitSdkCandidates\JoinShift.SLDPRT"},
        ),
    ):
        with ExpectError(ValueError):
            _ = PrepareJoined(Model, Target, 1795164617, Settings)
    assert Target.getvalue() == b""
