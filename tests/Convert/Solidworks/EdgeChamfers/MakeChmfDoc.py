from typing import NamedTuple

from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
from interchange.Enums.EnumGeometry import GeometryKind
from interchange.Enums.EnumValues import ValueKind
from interchange.Features.FeatureBody import DesignBody
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.Features.FeatureKinds import ChamferFeature
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.GeometryCurves import LineGeometry
from interchange.geometry.Models.Selection import SelectPathElem, Selection
from interchange.geometry.Models.Sketch import Sketch, SketchEntity
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.geometry.Models.Transform import Transform
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.geometry.Models.VectorSpace import SpaceVector
from interchange.Records.RecordConfig import Configuration
from interchange.Records.RecordParameter import Parameter, ParameterValue
from interchange.Records.RecordSource import CadSource


# one case holds the block the selected edge its distance face and one or two setbacks
class ChmfCase(NamedTuple):
    NameValue: str
    FolderValue: str
    WrittenAt: int
    LabelsValue: tuple[str, str, str]
    CornersValue: tuple[float, float, float, float]
    DepthValue: float
    PicksValue: tuple[tuple[float, float, float], tuple[float, float, float]]
    SetbacksValue: tuple[float, ...]


# both measured parts used the same authored block names
KMeasuredLabels = ("ChamferStockSketch", "ChamferStockBoss", "DistancePairEdgeChamfer")

# native receipts exist only for the two bevels of the measured block
KMeasuredChmfs = (
    ChmfCase(
        "EqualDistanceEdge",
        r"C:\KitChamferPairGenerated05\Packet\Candidates",
        1795331500,
        KMeasuredLabels,
        (-21.375, -30.875, 43.875, 14.625),
        18.75,
        ((43.875, 14.625, 9.375), (43.875, -8.125, 9.375)),
        (4.875,),
    ),
    ChmfCase(
        "UnequalDistanceEdge",
        r"C:\KitChamferPairGenerated05\Packet\Candidates",
        1795331500,
        KMeasuredLabels,
        (-21.375, -30.875, 43.875, 14.625),
        18.75,
        ((43.875, 14.625, 9.375), (11.25, 14.625, 9.375)),
        (4.875, 8.375),
    ),
)

# unmeasured bevels prove that no number or name is tied to the measured block
KOfflineChmfs = (
    ChmfCase(
        "EqualChamferOfflineGamma",
        r"C:\KitSdkCandidates",
        1795164000,
        ("Block outline", "Bevel block", "Even bevel"),
        (-12.5, 3.25, 27.75, 22),
        31.125,
        ((-12.5, 3.25, 15.5625), (-12.5, 12.625, 15.5625)),
        (2.625,),
    ),
    ChmfCase(
        "TwoChamferOfflineDelta",
        r"C:\KitSdkCandidates",
        1795164000,
        ("Slab outline", "Bevel slab", "Uneven bevel"),
        (5.5, -18.75, 46, 9.25),
        12.375,
        ((25.75, 9.25, 12.375), (25.75, -4.75, 12.375)),
        (6.125, 3.375),
    ),
)

# the first two cases are natively measured and the others change every number and name
KChmfCases = KMeasuredChmfs + KOfflineChmfs


# every driving size uses the document millimetres
def MakeLength(Value: float) -> ParameterValue:
    return ParameterValue(Value, ValueKind.KLength, "mm")


# the block and its bevel keep one rectangle one depth and two physical picks
def MakeChmfDoc(CaseValue: ChmfCase) -> CadDocument:
    SketchName, BossName, BevelName = CaseValue.LabelsValue
    LeftEdge, Bottom, Right, Upper = CaseValue.CornersValue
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
            f"edge/{SlotValue}",
            GeometryKind.KLine,
            LineGeometry(Corners[SlotValue], Corners[(SlotValue + 1) % 4]),
        )
        for SlotValue in range(4)
    )
    Setbacks = tuple(MakeLength(Value) for Value in CaseValue.SetbacksValue)
    Drivers = tuple(
        Parameter(
            f"parameter/bevel/{LabelText}", LabelText, Value, owner_id="feature/bevel"
        )
        for LabelText, Value in zip(("D1", "D3"), Setbacks, strict=False)
    )
    return CadDocument(
        CadSource("kit-neutral", "<authored-in-memory>", "0" * 64),
        (Configuration("configuration/default", "Default", active=True),),
        (
            Parameter(
                "parameter/depth",
                "D1",
                MakeLength(CaseValue.DepthValue),
                owner_id="feature/boss",
            ),
            *Drivers,
        ),
        (
            SupportPlane(
                "plane/front",
                "Front Plane",
                Transform(),
            ),
        ),
        (
            Sketch(
                "sketch/profile",
                SketchName,
                "plane/front",
                Edges,
                closed_profile_entity_ids=(tuple(EdgeValue.id for EdgeValue in Edges),),
            ),
        ),
        tuple(
            Selection(
                f"pick/{SlotValue}",
                f"{BossName} {RoleValue}",
                (SelectPathElem("feature", "feature/boss", RoleValue),),
                point=SpaceVector(*PointValue),
            )
            for SlotValue, (RoleValue, PointValue) in enumerate(
                zip(("edge", "distance face"), CaseValue.PicksValue, strict=True)
            )
        ),
        (
            FeatureStep(
                "feature/boss",
                BossName,
                FeatureKind.KExtrusion,
                0,
                sketch_id="sketch/profile",
                parameter_ids=("parameter/depth",),
                operation=BooleanOp.KCreate,
                definition=ExtrudeFeature(MakeLength(CaseValue.DepthValue)),
            ),
            FeatureStep(
                "feature/bevel",
                BevelName,
                FeatureKind.KChamfer,
                1,
                input_feature_ids=("feature/boss",),
                parameter_ids=tuple(Driver.id for Driver in Drivers),
                selection_ids=("pick/0", "pick/1"),
                definition=ChamferFeature(
                    Setbacks[0],
                    "two_distances" if len(Setbacks) == 2 else "equal_distance",
                    Setbacks[1] if len(Setbacks) == 2 else None,
                ),
            ),
        ),
        (DesignBody("body/boss", BossName, "feature/bevel"),),
        metadata={"name": CaseValue.NameValue},
    )
