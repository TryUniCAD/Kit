from collections.abc import Mapping
from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Core.Preparation.JoinedAxis.CheckAxisStep import (
    FiniteAxis,
)
from convert.Commands.Qualified.Joined.SplitBounds import (
    CheckJoinKeys,
    JoinScalar,
    SplitBounds,
)
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import FeatureKind
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.Features.FeaturePlaneAxis import PlaneAxis
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.GeometryCurves import LineGeometry
from interchange.Records.RecordParameter import Parameter


# opposite starting corners preserve exact millimetre coordinates without deriving them from rounded spans
def ReadJoinBounds(
    Document: CadDocument,
) -> dict[str, tuple[float, float, float, float]]:
    Result: dict[str, tuple[float, float, float, float]] = {}
    for Profile in Document.sketches:
        First, Third = Profile.entities[0].geometry, Profile.entities[2].geometry
        if type(First) is not LineGeometry or type(Third) is not LineGeometry:
            raise ValueError("joined sketches require ordered rectangle lines")
        Result[Profile.id] = (
            First.start.x,
            First.start.y,
            Third.start.x,
            Third.start.y,
        )
    return Result


# the last reference depends only on the absolute raised depth and never owns a blind driver
def ResizeAxis(Document: CadDocument, Raised: Parameter) -> FeatureStep:
    _, _, Hinge = Document.feature_timeline
    First, Second = Document.selections
    Definition = Hinge.definition
    if (
        Hinge.kind != FeatureKind.KReference
        or type(Definition) is not PlaneAxis
        or Hinge.parameter_ids
        or Hinge.selection_ids != (First.id, Second.id)
        or Definition.FirstPlaneSelectionId != First.id
        or Definition.SecondPlaneSelectionId != Second.id
    ):
        raise ValueError(
            "joined edits require the ordered finite axis after both bosses"
        )
    if Raised.value == Document.parameters[1].value:
        return Hinge
    Depth = JoinScalar(Raised.value.value)
    return ReplaceValue(Hinge, definition=FiniteAxis(Document, Depth))


# restoring native depths must bind the same exact metre value to the driver and its blind end
def SetJoinMetres(Document: CadDocument, Metres: Mapping[str, float]) -> CadDocument:
    CheckJoinKeys(Metres, {Driver.id for Driver in Document.parameters})
    if len(Document.parameters) != 2 or len(Document.feature_timeline) not in (2, 3):
        raise ValueError("joined edits require two producers and at most one axis")
    Drivers: list[Parameter] = []
    Steps: list[FeatureStep] = []
    for Driver, Feature in zip(
        Document.parameters, Document.feature_timeline[:2], strict=True
    ):
        Definition = Feature.definition
        if (
            type(Definition) is not ExtrudeFeature
            or Driver.value.unit != "m"
            or Driver.owner_id != Feature.id
            or Feature.parameter_ids != (Driver.id,)
            or Definition.length != Driver.value
        ):
            raise ValueError(
                "joined depth requires its own metre driver and matching blind end"
            )
        if Driver.id in Metres:
            Depth = JoinScalar(Metres[Driver.id])
            if Depth <= 0:
                raise ValueError("joined depth must be positive")
            Length = ReplaceValue(Driver.value, value=Depth)
            Driver = ReplaceValue(Driver, value=Length)
            Feature = ReplaceValue(
                Feature, definition=ReplaceValue(Definition, length=Length)
            )
        Drivers.append(Driver)
        Steps.append(Feature)
    if len(Document.feature_timeline) == 3:
        Steps.append(ResizeAxis(Document, Drivers[1]))
    return ReplaceValue(
        Document, parameters=tuple(Drivers), feature_timeline=tuple(Steps)
    )


# both footprints and absolute depths may move together even when either change alone would invalidate the join
def SetJoinedSizes(
    Document: CadDocument,
    Depths: Mapping[str, float],
    Bounds: Mapping[str, tuple[float, float, float, float]],
) -> CadDocument:
    CheckJoinKeys(Depths, {Driver.id for Driver in Document.parameters})
    CheckJoinKeys(Bounds, {Profile.id for Profile in Document.sketches})
    Native: dict[str, float] = {}
    Heights: list[float] = []
    for Driver in Document.parameters:
        Original = JoinScalar(Driver.value.value) / 0.001
        Updated = JoinScalar(Depths.get(Driver.id, Original))
        Heights.append(Updated)
        if Updated != Original:
            Native[Driver.id] = Updated * 0.001
    PlateDepth, BossDepth = Heights
    if not 0 < PlateDepth < BossDepth:
        raise ValueError(
            "joined boss depth must exceed the positive plate depth in millimetres"
        )
    Profiles = tuple(
        SplitBounds(Profile, Bounds[Profile.id]) if Profile.id in Bounds else Profile
        for Profile in Document.sketches
    )
    Changed = SetJoinMetres(ReplaceValue(Document, sketches=Profiles), Native)
    Plate, Raised = ReadJoinBounds(Changed).values()
    if not all(
        Plate[Index] < Raised[Index] < Raised[Index + 2] < Plate[Index + 2]
        for Index in (0, 1)
    ):
        raise ValueError(
            "joined boss must stay strictly inside the plate in millimetres"
        )
    return Changed
