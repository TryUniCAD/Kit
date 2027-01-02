from dataclasses import dataclass as DataClass
from math import cos as Cosine, pi as CircleRatio, sin as SinValue

from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Core.TypedResolved.Joined.Geometry.HingeCorners import (
    HingeCorners,
    HingeUnit,
)
from convert.adapters.solidworks.Core.TypedResolved.Joined.ReadHinge import ReadHinge
from interchange.document.Models.DocumentModel import CadDocument
from interchange.geometry.Models.Transform import Transform
from interchange.geometry.Models.VectorSpace import SpaceVector


# the directed support and source identities distinguish a finite preview from a saved plane feature
@DataClass(frozen=True, slots=True)
class HingeView:
    SourceDigest: str
    AxisId: str
    TopId: str
    RightId: str
    AngleRad: float
    FrameMm: Transform
    BordersMm: tuple[float, float, float, float]
    CornersMm: tuple[SpaceVector, ...]
    CenterMm: SpaceVector
    Direction: SpaceVector


# delaying display unit conversion preserves the native order of corner addition and direction normalization
def HingePointMm(Point: SpaceVector) -> SpaceVector:
    return SpaceVector(Point.x / 0.001, Point.y / 0.001, Point.z / 0.001)


# only acute rotations admit the preserved intersection and the original choice of support
def CheckHingeAngle(AngleRad: float) -> float:
    try:
        Angle = RequireScalar(AngleRad)
    except (TypeError, OverflowError) as Error:
        raise ValueError(
            "the hinged plane requires a finite angle in radians"
        ) from Error
    if not 0.0 < Angle < CircleRatio / 2.0:
        raise ValueError(
            "only acute unreversed angles from the right plane are supported"
        )
    return Angle


# the ordered intersection points toward negative z and rotates the positive right normal toward negative y
def ProjectHinge(Document: CadDocument, Angle: float) -> HingeView:
    AxisId, TopId, RightId, StartM, FinishM = ReadHinge(Document)
    Normal = HingeUnit((Cosine(Angle), -SinValue(Angle), 0.0))
    Vertical = HingeUnit((-Normal[1], Normal[0], 0.0))
    Frame = Transform(
        x_axis=SpaceVector(0.0, 0.0, -1.0),
        y_axis=SpaceVector(*Vertical),
        z_axis=SpaceVector(*Normal),
    )
    Borders, Corners, Center, Direction = HingeCorners(StartM, FinishM, Normal)
    UpperU, LowerU, UpperV, LowerV = Borders
    return HingeView(
        Document.source.sha256,
        AxisId,
        TopId,
        RightId,
        Angle,
        Frame,
        (UpperU / 0.001, LowerU / 0.001, UpperV / 0.001, LowerV / 0.001),
        tuple(HingePointMm(Point) for Point in Corners),
        HingePointMm(Center),
        Direction,
    )
