from typing import NamedTuple

from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
from interchange.Enums.EnumGeometry import GeometryKind
from interchange.Enums.EnumValues import ValueKind
from interchange.Features.FeatureBody import DesignBody
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.Features.FeatureKinds import ShellFeature
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.GeometryCurves import LineGeometry
from interchange.geometry.Models.Selection import SelectPathElem, Selection
from interchange.geometry.Models.Sketch import Sketch, SketchEntity
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.geometry.Models.Transform import Transform
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.Records.RecordConfig import Configuration
from interchange.Records.RecordParameter import Parameter, ParameterValue
from interchange.Records.RecordSource import CadSource


# one case holds the block its removed upper cap and the wall that remains
class ShellCase(NamedTuple):
    NameValue: str
    FolderValue: str
    WrittenAt: int
    LabelsValue: tuple[str, str, str]
    CornersValue: tuple[float, float, float, float]
    DepthValue: float
    WallValue: float


# the generation record used the same authored names for its three parts
KRecordedLabels = ("ShellStockSketch", "ShellStockBoss", "OpenShell")

# these three cases have generation records
KRecordedCases = (
    ShellCase(
        "OpenShellCalibration",
        r"C:\KitOpenShellGenerated01\Working",
        1765500071,
        KRecordedLabels,
        (-26.5, -20.5, 26.5, 20.5),
        28,
        2.8,
    ),
    ShellCase(
        "OpenShellTranslated",
        r"C:\KitOpenShellGenerated01\Working",
        1765500071,
        KRecordedLabels,
        (-22.5, -31.25, 39.5, 6.75),
        36,
        4.15,
    ),
    ShellCase(
        "OpenShellDistinct",
        r"C:\KitOpenShellGenerated01\Working",
        1765500071,
        KRecordedLabels,
        (-25.5, -26.5, 19.5, 41.5),
        23,
        1.875,
    ),
)

# the last two cases change every number and name
KShellCases = (
    *KRecordedCases,
    ShellCase(
        "OpenShellOfflineGamma",
        r"C:\KitSdkCandidates",
        1795164000,
        ("Tray outline", "Tray block", "Tray cavity"),
        (4.25, -17.5, 87.75, 12.375),
        9.625,
        1.0625,
    ),
    ShellCase(
        "OpenShellOfflineDelta",
        r"C:\KitSdkCandidates",
        1795164000,
        ("Cup outline", "Cup block", "Cup cavity"),
        (-41.125, 6.5, -20.375, 30.25),
        64.5,
        7.375,
    ),
)


# every driving size uses the document millimetres
def MakeLength(Value: float) -> ParameterValue:
    return ParameterValue(float(Value), ValueKind.KLength, "mm")


# the block and its cavity keep one rectangle one depth one removed cap and one wall
def MakeShellDoc(CaseValue: ShellCase) -> CadDocument:
    SketchName, BossName, ShellName = CaseValue.LabelsValue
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
            f"edge/{SlotIndex}",
            GeometryKind.KLine,
            LineGeometry(Corners[SlotIndex], Corners[(SlotIndex + 1) % 4]),
        )
        for SlotIndex in range(4)
    )
    Depth, WallSize = MakeLength(CaseValue.DepthValue), MakeLength(CaseValue.WallValue)
    return CadDocument(
        CadSource("kit-neutral", "<authored-in-memory>", "0" * 64),
        (Configuration("configuration/default", "Default", active=True),),
        (
            Parameter("parameter/depth", "D1", Depth, owner_id="feature/boss"),
            Parameter("parameter/wall", "D1", WallSize, owner_id="feature/shell"),
        ),
        (SupportPlane("plane/front", "Front Plane", Transform()),),
        (
            Sketch(
                "sketch/profile",
                SketchName,
                "plane/front",
                Edges,
                closed_profile_entity_ids=(tuple(EdgeValue.id for EdgeValue in Edges),),
            ),
        ),
        (
            Selection(
                "pick/cap",
                f"{BossName} removed cap",
                (SelectPathElem("feature", "feature/boss", "face:1"),),
            ),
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
                definition=ExtrudeFeature(Depth),
            ),
            FeatureStep(
                "feature/shell",
                ShellName,
                FeatureKind.KShell,
                1,
                input_feature_ids=("feature/boss",),
                parameter_ids=("parameter/wall",),
                selection_ids=("pick/cap",),
                definition=ShellFeature(WallSize, False),
            ),
        ),
        (DesignBody("body/shell", ShellName, "feature/shell"),),
        metadata={"name": CaseValue.NameValue},
    )
