from math import cos as Cosine, pi as HalfTurn, sin as SineAngle

from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
from interchange.Enums.EnumGeometry import GeometryKind
from interchange.Enums.EnumUnits import UnitSystem
from interchange.Enums.EnumValues import ParameterRole, ValueKind
from interchange.Features.FeatureBody import DesignBody
from interchange.Features.FeatureExtrude import ExtrudeEnd, ExtrudeFeature
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.GeometryCurves import ArcGeometry, LineGeometry
from interchange.geometry.Models.Sketch import Sketch, SketchEntity
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.geometry.Models.Transform import Transform
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.geometry.Models.VectorSpace import SpaceVector
from interchange.Records.RecordConfig import Configuration
from interchange.Records.RecordParameter import Parameter, ParameterValue
from interchange.Records.RecordSource import CadSource

# the two disclosed requests supply independent centres radii straight lengths angles and depths in metres and radians
KCapsuleInputs: dict[
    str, tuple[str, tuple[float, float], float, float, float, float]
] = {
    "Front": (
        "CapsuleBossOne",
        (-0.003817, 0.005963),
        0.005127,
        0.022619,
        0.289,
        0.011827,
    ),
    "Top": (
        "CapsuleBossTwo",
        (0.007193, -0.006347),
        0.008239,
        0.031733,
        -0.617,
        0.017311,
    ),
}


# the independent tangent construction locates all four joins before either arc receives its angular interval
def CapsuleEdges(
    Center: PlaneVector, Radius: float, Straight: float, Angle: float
) -> tuple[SketchEntity, ...]:
    AlongX, AlongY = Cosine(Angle), SineAngle(Angle)
    HalfX, HalfY = AlongX * Straight / 2, AlongY * Straight / 2
    LeftEnd = PlaneVector(Center.x - HalfX, Center.y - HalfY)
    RightEnd = PlaneVector(Center.x + HalfX, Center.y + HalfY)
    RiseX, RiseY = -AlongY * Radius, AlongX * Radius
    Lower = LineGeometry(
        PlaneVector(LeftEnd.x - RiseX, LeftEnd.y - RiseY),
        PlaneVector(RightEnd.x - RiseX, RightEnd.y - RiseY),
    )
    Upper = LineGeometry(
        PlaneVector(RightEnd.x + RiseX, RightEnd.y + RiseY),
        PlaneVector(LeftEnd.x + RiseX, LeftEnd.y + RiseY),
    )
    Start = Angle - HalfTurn / 2
    ReturnAngle = Angle + HalfTurn / 2
    Right = ArcGeometry(RightEnd, Radius, Start, Start + HalfTurn)
    LeftArc = ArcGeometry(LeftEnd, Radius, ReturnAngle, ReturnAngle + HalfTurn)
    return (
        SketchEntity("edge/lower", GeometryKind.KLine, Lower),
        SketchEntity("edge/right", GeometryKind.KArcGeometry, Right),
        SketchEntity("edge/upper", GeometryKind.KLine, Upper),
        SketchEntity("edge/left", GeometryKind.KArcGeometry, LeftArc),
    )


# a depth edit must leave the rotated neutral profile and the selected support unchanged
def MakeCapsuleDoc(
    Support: str,
    DepthMetres: float | None = None,
    UnitsValue: UnitSystem = UnitSystem.KMeter,
) -> CadDocument:
    NameValue, Center, Radius, Straight, Angle, Depth = KCapsuleInputs[Support]
    Scale = 1000.0 if UnitsValue == UnitSystem.KMillimeter else 1.0
    Position = PlaneVector(Center[0] * Scale, Center[1] * Scale)
    Entities = CapsuleEdges(Position, Radius * Scale, Straight * Scale, Angle)
    Frame = Transform()
    if Support == "Top":
        Frame = Transform(
            y_axis=SpaceVector(0.0, 0.0, -1.0), z_axis=SpaceVector(0.0, 1.0, 0.0)
        )
    Plane = SupportPlane("plane/" + Support, Support + " Plane", Frame)
    Profile = Sketch(
        "sketch/profile",
        "Sketch1",
        Plane.id,
        Entities,
        closed_profile_entity_ids=(tuple(Entity.id for Entity in Entities),),
    )
    Distance = Depth if DepthMetres is None else DepthMetres
    Length = ParameterValue(Distance * Scale, ValueKind.KLength, UnitsValue.value)
    Feature = FeatureStep(
        "feature/boss",
        "Boss-Extrude1",
        FeatureKind.KExtrusion,
        0,
        sketch_id=Profile.id,
        parameter_ids=("parameter/depth",),
        operation=BooleanOp.KCreate,
        definition=ExtrudeFeature(Length, ExtrudeEnd.KBlind),
    )
    Driver = Parameter(
        "parameter/depth", "D1", Length, ParameterRole.KDriving, owner_id=Feature.id
    )
    return CadDocument(
        CadSource("kit-neutral", "<authored-in-memory>", "0" * 64),
        (Configuration("configuration/default", "authored configuration", True),),
        (Driver,),
        (Plane,),
        (Profile,),
        (),
        (Feature,),
        (DesignBody("body/boss", Feature.name, Feature.id),),
        metadata={"name": NameValue},
        units=UnitsValue,
    )
