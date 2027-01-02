from collections.abc import Mapping
from dataclasses import replace as ReplaceValue
from typing import cast as CastValue

from convert.adapters.solidworks.Archive.Construction.OffsetPlane.OffBaseFrame import (
    OffBaseFrame,
)
from convert.adapters.solidworks.Archive.Construction.OffsetPlane.OffsetFrame import (
    OffsetFrame,
)
from convert.adapters.solidworks.Archive.Construction.Styles.ReadStyleNum import (
    ReadStyleNum,
)
from convert.adapters.solidworks.Core.Preparation.OffsetPlane.PlanOffPart import (
    PlanOffPart,
)
from convert.Commands.Qualified.PartDesign import PartDesign
from convert.Commands.Qualified.ProjectPartJson import KPartLocator
from convert.Commands.Qualified.ReadPartSizes import ReadPartSizes
from convert.Commands.Qualified.SetPartSizes import SizeFeature, SizeParameter
from convert.Commands.Qualified.SizeSketch import SizeSketch
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureKinds import RefPlaneFeature
from interchange.geometry.Models.Transform import Transform
from interchange.geometry.Models.VectorSpace import SpaceVector


# changing only the side keeps every driver while a length edit must name at least one independent parameter
def OffLengths(
    Current: dict[str, float], Changes: Mapping[str, float], Reverse: bool | None
) -> dict[str, float]:
    if not isinstance(CastValue(object, Changes), Mapping):
        raise TypeError("Offset sizes require a mapping of parameter IDs")
    Updates = dict(Changes)
    if (not Updates and Reverse is None) or not Updates.keys() <= Current.keys():
        raise ValueError("Select independent SOLIDWORKS offset parameter IDs")
    Wanted = Current.copy()
    for KeyId, Value in Updates.items():
        Length = ReadStyleNum(Value, "Offset part length")
        if Length <= 0:
            raise ValueError("Offset driving values must be finite and positive")
        Wanted[KeyId] = Length
    return Wanted


# the plane side belongs to the translated support while all three driving lengths must remain positive
def SetOffSizes(
    Document: CadDocument,
    Changes: Mapping[str, float],
    Reverse: bool | None = None,
) -> CadDocument:
    if Reverse is not None and type(CastValue(object, Reverse)) is not bool:
        raise TypeError("Offset plane reversal must be boolean")
    Locator = Document.metadata.get(KPartLocator)
    if type(Locator) is not str:
        raise ValueError("Missing original offset part destination")
    PlanValue, Offset = PlanOffPart(
        ReplaceValue(PartDesign(Document, Locator), capabilities=frozenset())
    )
    Datum, Creator = Document.feature_timeline
    Definition = Datum.definition
    Principal, Carrier = Document.support_planes
    if (
        type(Definition) is not RefPlaneFeature
        or Definition.reference_plane_id != Principal.id
        or any(Driver.value.unit != "mm" for Driver in Document.parameters)
    ):
        raise ValueError(
            "Offset edits require the principal support and millimetre drivers"
        )
    Current = ReadPartSizes(Document)
    Wanted = OffLengths(Current, Changes, Reverse)
    Before = {Driver.id: Driver for Driver in Document.parameters}
    After = {Driver.id: SizeParameter(Driver, Wanted) for Driver in Document.parameters}
    Distance = Wanted[Datum.parameter_ids[0]]
    Flipped = Offset.IsReversed if Reverse is None else Reverse
    Signed = -Distance if Flipped else Distance
    Frame = OffsetFrame(OffBaseFrame(PlanValue.AxisValue), Signed)
    Placement = Transform(
        SpaceVector(*Frame.OriginValue),
        SpaceVector(*Frame.AxisU),
        SpaceVector(*Frame.AxisV),
        SpaceVector(*Frame.NormalValue),
    )
    Shifted = ReplaceValue(
        Definition, offset=ReplaceValue(Definition.offset, value=Signed)
    )
    Edited = ReplaceValue(
        Document,
        parameters=tuple(After.values()),
        support_planes=(Principal, ReplaceValue(Carrier, transform=Placement)),
        sketches=(SizeSketch(Document.sketches[0], Current, Wanted),),
        feature_timeline=(
            ReplaceValue(Datum, definition=Shifted),
            SizeFeature(Creator, Before, After),
        ),
    )
    Edited.assert_valid()
    _ = PlanOffPart(ReplaceValue(PartDesign(Edited, Locator), capabilities=frozenset()))
    return Edited
