from convert.adapters.solidworks.Archive.Construction.Styles.ReadStyleText import (
    ReadStyleText,
)
from convert.adapters.solidworks.Core.Preparation.DefaultPartTree import DefaultPartTree
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import FeatureKind
from interchange.Features.FeaturePlaneAxis import PlaneAxis
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.Sketch import Sketch
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.geometry.Models.VectorSpace import SpaceVector


# local axes share native name and id namespaces with both producers and the implicit system features
def CheckAxisIds(Document: CadDocument, AxisStep: FeatureStep) -> None:
    Defaults = DefaultPartTree("Front Plane", 0)
    Owners: tuple[SupportPlane | Sketch | FeatureStep, ...] = (
        *Document.support_planes,
        *Document.sketches,
        *Document.feature_timeline,
    )
    Reserved = (
        *(Label for _, Label in Defaults.FolderValues),
        Defaults.CabinetName,
        Defaults.OriginName,
        *(Owner.name for Owner in Owners if Owner is not AxisStep),
    )
    Label = ReadStyleText(AxisStep.name, "axis feature")
    if (
        not Label.strip()
        or not Label.isprintable()
        or Label.casefold() in {Other.casefold() for Other in Reserved}
    ):
        raise ValueError("finite axis requires a distinct printable name")
    IdValues = (
        *(Owner.id for Owner in Owners),
        *(Entry.id for Entry in Document.selections),
        *(Driver.id for Driver in Document.parameters),
        Document.bodies[0].id,
        Document.configurations[0].id,
        f"{Document.feature_timeline[0].id}:historical-stock",
    )
    if any(not Value.strip() for Value in IdValues) or len(set(IdValues)) != len(
        IdValues
    ):
        raise ValueError("finite axis requires distinct nonempty owner ids")


# clipping in metres before display conversion preserves the measured endpoints through depth edits and restoration
def FiniteAxis(Document: CadDocument, Depth: float) -> PlaneAxis:
    Center = Depth * 0.5
    Border = Center + Depth * 0.05
    First, Second = Document.selections
    return PlaneAxis(
        First.id,
        Second.id,
        SpaceVector(0.0, 0.0, (Center + Border) / 0.001),
        SpaceVector(0.0, 0.0, (Center - Border) / 0.001),
    )


# endpoint snapshots must match the measured top display after the seed rises above the origin plate
def CheckAxisStep(Document: CadDocument, Depth: float) -> str:
    _, Raised, Final = Document.feature_timeline
    CheckAxisIds(Document, Final)
    First, Second = Document.selections
    Expected = FeatureStep(
        Final.id,
        Final.name,
        FeatureKind.KReference,
        Final.order,
        selection_ids=(First.id, Second.id),
        definition=FiniteAxis(Document, Depth),
    )
    if type(Final.order) is not int or Final.order <= Raised.order or Final != Expected:
        raise ValueError(
            "expected an unsuppressed finite Top then Right axis after the joined boss"
        )
    return Final.name
