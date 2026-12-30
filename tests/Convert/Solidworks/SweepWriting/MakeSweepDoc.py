from math import pi as PiValue
from typing import NamedTuple

from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
from interchange.Enums.EnumGeometry import GeometryKind
from interchange.Enums.EnumValues import ValueKind
from interchange.Features.FeatureBody import DesignBody
from interchange.Features.FeatureStep import FeatureStep
from interchange.Features.SweepFeature import SweepFeature
from interchange.geometry.Models.GeometryCurves import ArcGeometry, CircleGeometry
from interchange.geometry.Models.Sketch import (
    ConstraintRef,
    Sketch,
    SketchEntity,
    SketchRelation,
)
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.geometry.Models.Transform import Transform
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.geometry.Models.VectorSpace import SpaceVector
from interchange.Records.RecordConfig import Configuration
from interchange.Records.RecordParameter import Parameter, ParameterValue
from interchange.Records.RecordSource import CadSource


# one case holds the section diameter the path radius and the density of a round bar
class SweepCase(NamedTuple):
    NameValue: str
    FolderValue: str
    WrittenAt: int
    LabelsValue: tuple[str, str, str]
    DiameterValue: float
    RadiusValue: float
    DensityValue: float


# both measured parts used the same authored sketch and feature names
KMeasuredLabels = ("SweepSection", "SweepPath", "OrdinarySweptBoss")

# native receipts exist only for these two round bars
KMeasuredSweeps = (
    SweepCase(
        "SweepArcNear",
        r"C:\KitSweepCold02\Packet\Candidates",
        1794000000,
        KMeasuredLabels,
        0.004321 * 1000 * 2,
        0.028703 * 1000,
        1031.7,
    ),
    SweepCase(
        "SweepArcWide",
        r"C:\KitSweepCold02\Packet\Candidates",
        1794000000,
        KMeasuredLabels,
        0.005713 * 1000 * 2,
        0.041297 * 1000,
        1031.7,
    ),
)

# unmeasured bars prove that no size or density is tied to the measured parts
KOfflineSweeps = (
    SweepCase(
        "SweepArcOfflineGamma",
        r"C:\KitSdkCandidates",
        1795164000,
        KMeasuredLabels,
        6.35,
        52.875,
        2710.0,
    ),
    SweepCase(
        "SweepArcOfflineDelta",
        r"C:\KitSdkCandidates",
        1795164000,
        ("PipeCircle", "PipeElbow", "PipeBend"),
        17.25,
        33.5,
        7850.0,
    ),
)

# the measured radii were authored in metres and the last two cases change every number
KSweepCases = KMeasuredSweeps + KOfflineSweeps

# each named plane keeps its own normal and both sketch axes
KPlaneAxes = {
    "Front Plane": ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)),
    "Right Plane": ((0.0, 0.0, -1.0), (0.0, 1.0, 0.0), (1.0, 0.0, 0.0)),
}


# both supports pass through the part origin
def MakeSupport(NameValue: str) -> SupportPlane:
    return SupportPlane(
        NameValue,
        NameValue,
        Transform(
            SpaceVector(0.0, 0.0, 0.0),
            *(SpaceVector(*AxisValue) for AxisValue in KPlaneAxes[NameValue]),
        ),
    )


# a driving number belongs to the sketch or body that it sizes
def MakeDriver(
    OwnerId: str, NameValue: str, SizeValue: float, UnitValue: str = "mm"
) -> Parameter:
    return Parameter(
        f"{OwnerId}-{NameValue}",
        NameValue,
        ParameterValue(
            SizeValue,
            ValueKind.KLength if UnitValue == "mm" else ValueKind.KQuantity,
            UnitValue,
        ),
        owner_id=OwnerId,
    )


# the section is one full circle whose centre stays on the origin
def MakeSection(CaseValue: SweepCase, DriverId: str) -> Sketch:
    Circle = SketchEntity(
        "section-circle",
        GeometryKind.KCircle,
        CircleGeometry(PlaneVector(0.0, 0.0), CaseValue.DiameterValue / 2),
    )
    return Sketch(
        "section",
        CaseValue.LabelsValue[0],
        "Right Plane",
        (Circle,),
        (
            SketchRelation(
                "section-origin", "fixed", (ConstraintRef(Circle.id, "center"),)
            ),
            SketchRelation(
                "section-size", "diameter", (ConstraintRef(Circle.id),), DriverId
            ),
        ),
        (DriverId,),
        ((Circle.id,),),
    )


# the path is a quarter arc that starts on the origin and stays tangent to the part axis
def MakePath(CaseValue: SweepCase, DriverId: str) -> Sketch:
    Radius = CaseValue.RadiusValue
    ArcEntity = SketchEntity(
        "path-arc",
        GeometryKind.KArcGeometry,
        ArcGeometry(PlaneVector(0.0, Radius), Radius, -PiValue / 2, 0.0),
    )
    Center, Start, Finish = (
        ConstraintRef(ArcEntity.id, RoleValue)
        for RoleValue in ("center", "start", "end")
    )
    return Sketch(
        "path",
        CaseValue.LabelsValue[1],
        "Front Plane",
        (ArcEntity,),
        (
            SketchRelation("path-origin", "fixed", (Start,)),
            SketchRelation("path-vertical", "vertical", (Center, Start)),
            SketchRelation("path-horizontal", "horizontal", (Finish, Center)),
            SketchRelation(
                "path-size", "radius", (ConstraintRef(ArcEntity.id),), DriverId
            ),
        ),
        (DriverId,),
    )


# the portable model holds only authored sketches sizes density and the sweep links
def MakeSweepDoc(CaseValue: SweepCase) -> CadDocument:
    Diameter = MakeDriver("section", "D1", CaseValue.DiameterValue)
    Radius = MakeDriver("path", "D1", CaseValue.RadiusValue)
    Section = MakeSection(CaseValue, Diameter.id)
    PathSketch = MakePath(CaseValue, Radius.id)
    SweepStep = FeatureStep(
        "sweep",
        CaseValue.LabelsValue[2],
        FeatureKind.KSweep,
        1,
        sketch_id=Section.id,
        operation=BooleanOp.KCreate,
        definition=SweepFeature(PathSketch.id),
    )
    SolidBody = DesignBody("bar", SweepStep.name, SweepStep.id)
    return CadDocument(
        CadSource("neutral", "", ""),
        (Configuration("default", "Default", True),),
        (
            Diameter,
            Radius,
            MakeDriver(SolidBody.id, "Density", CaseValue.DensityValue, "kg/m3"),
        ),
        (MakeSupport("Front Plane"), MakeSupport("Right Plane")),
        (Section, PathSketch),
        (),
        (SweepStep,),
        (SolidBody,),
        metadata={"name": CaseValue.NameValue},
    )
