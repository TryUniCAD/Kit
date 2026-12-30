from hashlib import sha256 as CalcSha
from typing import NamedTuple

from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
from interchange.Enums.EnumGeometry import GeometryKind
from interchange.Enums.EnumValues import ValueKind
from interchange.Features.FeatureBody import DesignBody
from interchange.Features.FeatureExtrude import ExtrudeEnd, ExtrudeFeature
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.GeometryCurves import CircleGeometry, LineGeometry
from interchange.geometry.Models.Selection import SelectPathElem, Selection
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


# one rectangle prism is described by its names sketch corners and blind depth
class StockCase(NamedTuple):
    FeatureName: str
    SketchName: str
    CornersValue: tuple[float, float, float, float]
    DepthValue: float
    PlaneName: str


# one case holds both stocks and the circular tool that cuts only the first stock
class CutCase(NamedTuple):
    NameValue: str
    WrittenAt: int
    StocksValue: tuple[StockCase, StockCase]
    CircleValue: tuple[float, float, float]
    CutNames: tuple[str, str]


# the native receipt exists only for this pair of blocks
KMeasuredCuts = (
    CutCase(
        "GeneratedTwoStockGraph01",
        1765500071,
        (
            StockCase(
                "SteadyStock", "SteadyProfile", (12, -12, 30, -4), 12, "stock:1:plane"
            ),
            StockCase(
                "MovingStock", "MovingProfile", (-16, 4, -2, 12), 10, "stock:2:plane"
            ),
        ),
        (21, 0, 8),
        ("ThroughProfile", "ThroughFeature"),
    ),
)

# an enclosed unmeasured hole proves that no number is tied to the measured part
KHoleCuts = (
    CutCase(
        "ThroughHoleOfflineGamma",
        1795164000,
        (
            StockCase(
                "Drilled plate",
                "Plate outline",
                (-9.25, -15.5, 19.75, -1),
                13.625,
                "Front Plane",
            ),
            StockCase(
                "Loose block",
                "Block outline",
                (-20.5, 8.25, -6, 19),
                31.875,
                "Right Plane",
            ),
        ),
        (5.125, -7.75, 2.375),
        ("Hole circle", "Through hole"),
    ),
)

# an open side notch covers the other admitted cut shape
KNotchCuts = (
    CutCase(
        "ThroughNotchOfflineDelta",
        1795164000,
        (
            StockCase(
                "Notched plate",
                "Plate outline",
                (3.5, 2.25, 40.125, 27),
                6.75,
                "Front Plane",
            ),
            StockCase(
                "Loose block",
                "Block outline",
                (10.5, -30, 22, -4.5),
                18.25,
                "Right Plane",
            ),
        ),
        (3.125, 14.5, 5.625),
        ("Notch circle", "Through notch"),
    ),
)

# the first case is natively measured and the other cases change every number and name
KCutCases = KMeasuredCuts + KHoleCuts + KNotchCuts

# the front and right default planes keep their canonical axes in every case
KFrames = (((1, 0, 0), (0, 1, 0), (0, 0, 1)), ((0, 0, -1), (0, 1, 0), (1, 0, 0)))


# each stock owns its plane rectangle axis relations and one driving depth
def MakeStock(
    IndexValue: int, StockValue: StockCase
) -> tuple[SupportPlane, Sketch, Parameter, FeatureStep]:
    FeatureId = f"stock:{IndexValue}"
    Frame = Transform(
        SpaceVector(0, 0, 0),
        *(SpaceVector(*AxisVector) for AxisVector in KFrames[IndexValue]),
    )
    LeftEdge, Bottom, Right, Upper = StockValue.CornersValue
    Corners = tuple(
        PlaneVector(XValue, YValue)
        for XValue, YValue in (
            (LeftEdge, Bottom),
            (Right, Bottom),
            (Right, Upper),
            (LeftEdge, Upper),
        )
    )
    Edges = tuple(
        SketchEntity(
            f"{FeatureId}:edge:{SlotValue}",
            GeometryKind.KLine,
            LineGeometry(Corners[SlotValue], Corners[(SlotValue + 1) % 4]),
        )
        for SlotValue in range(4)
    )
    Length = ParameterValue(StockValue.DepthValue, ValueKind.KLength, "mm")
    return (
        SupportPlane(f"{FeatureId}:plane", StockValue.PlaneName, Frame),
        Sketch(
            f"{FeatureId}:sketch",
            StockValue.SketchName,
            f"{FeatureId}:plane",
            Edges,
            tuple(
                SketchRelation(
                    f"{EdgeValue.id}:axis",
                    ("horizontal", "vertical")[SlotValue % 2],
                    (ConstraintRef(EdgeValue.id),),
                )
                for SlotValue, EdgeValue in enumerate(Edges)
            ),
            closed_profile_entity_ids=(tuple(EdgeValue.id for EdgeValue in Edges),),
        ),
        Parameter(f"{FeatureId}:D1", "D1", Length, owner_id=FeatureId),
        FeatureStep(
            FeatureId,
            StockValue.FeatureName,
            FeatureKind.KExtrusion,
            IndexValue,
            sketch_id=f"{FeatureId}:sketch",
            parameter_ids=(f"{FeatureId}:D1",),
            operation=BooleanOp.KCreate,
            definition=ExtrudeFeature(Length),
        ),
    )


# two separate blocks and one through cut that removes material from only the first block
def MakeCutDoc(CaseValue: CutCase) -> CadDocument:
    Planes, Sketches, Drivers, Features = zip(
        *(MakeStock(*RowValue) for RowValue in enumerate(CaseValue.StocksValue)),
        strict=True,
    )
    XValue, YValue, Radius = CaseValue.CircleValue
    Profile = Sketch(
        "cut:sketch",
        CaseValue.CutNames[0],
        Planes[0].id,
        (
            SketchEntity(
                "cut:circle",
                GeometryKind.KCircle,
                CircleGeometry(PlaneVector(XValue, YValue), Radius),
            ),
        ),
        closed_profile_entity_ids=(("cut:circle",),),
    )
    Through = FeatureStep(
        "cut",
        CaseValue.CutNames[1],
        FeatureKind.KExtrusion,
        2,
        input_feature_ids=(Features[0].id,),
        sketch_id=Profile.id,
        selection_ids=("cut:body",),
        operation=BooleanOp.KCutOperation,
        definition=ExtrudeFeature(
            None, end_condition=ExtrudeEnd.KThroughAll, direction=SpaceVector(0, 0, 1)
        ),
    )
    return CadDocument(
        CadSource(
            "kit.neutral",
            "authored two block cut",
            CalcSha(CaseValue.NameValue.encode()).hexdigest(),
        ),
        (Configuration("config:default", "Default", active=True),),
        Drivers,
        Planes,
        (*Sketches, Profile),
        (
            Selection(
                "cut:body",
                "Selected stock",
                (SelectPathElem("feature", Features[0].id, "body"),),
            ),
        ),
        (*Features, Through),
        (
            DesignBody("body:untouched", Features[1].name, Features[1].id),
            DesignBody("body:result", Through.name, Through.id),
        ),
        metadata={"name": CaseValue.NameValue},
    )
