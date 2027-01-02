from dataclasses import replace as ReplaceValue

from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import FeatureKind
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.Features.FeaturePlaneAxis import PlaneAxis
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.Selection import Selection, SelectPathElem
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.geometry.Models.Transform import KAxisX, KAxisY, KOriginZero, Transform
from interchange.geometry.Models.VectorSpace import SpaceVector
from interchange.Records.RecordParameter import Parameter
from tests.Convert.Solidworks.JoinedBoss.MakeJoinedDoc import (
    KStockBounds,
    MakeJoinedDoc,
)

# the three disclosed heights share one origin based plate with unequal principal spans
KAxisPlate: KStockBounds = (0.0, 0.0, 120.0, 90.0, 5.75)

# the raised stock determines the clip height before any dependent datum is created
KAxisSeed: KStockBounds = (87.0, 34.0, 98.0, 43.0, 12.25)


# equivalent metre drivers must keep the original owner identities and matching typed blind ends
def MetreStock(Model: CadDocument) -> CadDocument:
    Drivers: list[Parameter] = []
    Steps: list[FeatureStep] = []
    for Driver, Owner in zip(Model.parameters, Model.feature_timeline, strict=True):
        assert isinstance(Owner.definition, ExtrudeFeature)
        Length = ReplaceValue(
            Driver.value, value=float(Driver.value.value) * 0.001, unit="m"
        )
        Drivers.append(ReplaceValue(Driver, value=Length))
        Steps.append(
            ReplaceValue(
                Owner, definition=ReplaceValue(Owner.definition, length=Length)
            )
        )
    return ReplaceValue(Model, parameters=tuple(Drivers), feature_timeline=tuple(Steps))


# the finite interval follows the top display border and points toward negative model depth
def MakeAxisDoc(
    NameValue: str,
    Plate: KStockBounds = KAxisPlate,
    Raised: KStockBounds = KAxisSeed,
    Metres: bool = False,
) -> CadDocument:
    Model = MakeJoinedDoc(NameValue, Plate, Raised)
    if Metres:
        Model = MetreStock(Model)
    Inward = SpaceVector(0.0, 0.0, -1.0)
    Upper = SupportPlane(
        "plane:top", "Top Plane", Transform(KOriginZero, KAxisX, Inward, KAxisY)
    )
    Right = SupportPlane(
        "plane:right", "Right Plane", Transform(KOriginZero, Inward, KAxisY, KAxisX)
    )
    First = Selection(
        "pick:top", Upper.name, (SelectPathElem("support_plane", Upper.id),)
    )
    Second = Selection(
        "pick:right", Right.name, (SelectPathElem("support_plane", Right.id),)
    )
    Depth = Raised[4] * 0.001
    Center = Depth * 0.5
    Margin = Center + Depth * 0.05
    Start = SpaceVector(0.0, 0.0, (Center + Margin) / 0.001)
    Finish = SpaceVector(0.0, 0.0, (Center - Margin) / 0.001)
    Hinge = FeatureStep(
        "axis:hinge",
        "HingeAxis",
        FeatureKind.KReference,
        2,
        selection_ids=(First.id, Second.id),
        definition=PlaneAxis(First.id, Second.id, Start, Finish),
    )
    return ReplaceValue(
        Model,
        support_planes=(*Model.support_planes, Upper, Right),
        selections=(First, Second),
        feature_timeline=(*Model.feature_timeline, Hinge),
    )
