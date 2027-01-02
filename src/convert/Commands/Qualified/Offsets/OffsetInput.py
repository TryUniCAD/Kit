from dataclasses import replace as ReplaceValue
from typing import cast as CastValue

from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.Commands.Qualified.PartDesign import PartDesign
from convert.Commands.Qualified.ProjectPartJson import KPartLocator
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.Features.FeatureKinds import RefPlaneFeature

# the signed placement has to survive a side change even when all original driver magnitudes remain unchanged
KOffReversed = "solidworks.offset_reversed"


# distinct metre words can share a millimetre display so regeneration needs both exact source lengths
KOffsetMetres = "solidworks.offset_metres"


# a translated profile needs the plane owner checked before using any ordinary boss editing paths
def HasOffset(Document: CadDocument) -> bool:
    return any(
        isinstance(Entry.definition, RefPlaneFeature)
        for Entry in Document.feature_timeline
    )


# editing and preview use only the principal support and the current neutral feature graph
def OffDesign(Document: CadDocument) -> CadDocument:
    Locator = Document.metadata.get(KPartLocator)
    if type(Locator) is not str:
        raise ValueError("Missing original offset destination")
    return ReplaceValue(PartDesign(Document, Locator), capabilities=frozenset())


# plane reversal changes the sign of the feature definition while leaving the driver magnitude positive
def IsOffReverse(Document: CadDocument) -> bool:
    Plane = Document.feature_timeline[0].definition
    if type(Plane) is not RefPlaneFeature:
        raise ValueError("Missing offset plane definition")
    return RequireScalar(Plane.offset.value) < 0


# each length is repeated by its owner while the sketch radius and carrier coordinates stay in millimetres
def SetOffUnits(
    Document: CadDocument, Distance: float, Depth: float, Units: str
) -> CadDocument:
    Driver, Radius, Length = Document.parameters
    Datum, Creator = Document.feature_timeline
    Plane = Datum.definition
    Extrusion = Creator.definition
    if type(Plane) is not RefPlaneFeature or type(Extrusion) is not ExtrudeFeature:
        raise ValueError("Offset dimensions require a plane and an extrusion")
    Travel = ReplaceValue(Driver.value, value=Distance, unit=Units)
    Signed = ReplaceValue(
        Travel, value=-Distance if IsOffReverse(Document) else Distance
    )
    Height = ReplaceValue(Length.value, value=Depth, unit=Units)
    return ReplaceValue(
        Document,
        parameters=(
            ReplaceValue(Driver, value=Travel),
            Radius,
            ReplaceValue(Length, value=Height),
        ),
        feature_timeline=(
            ReplaceValue(Datum, definition=ReplaceValue(Plane, offset=Signed)),
            ReplaceValue(Creator, definition=ReplaceValue(Extrusion, length=Height)),
        ),
    )


# archived native magnitudes must project to the same restored dimensions before full source regeneration
def NativeOffInput(Document: CadDocument) -> CadDocument:
    Native = Document.metadata.get(KOffsetMetres)
    if not isinstance(Native, tuple):
        raise ValueError("Missing original offset lengths")
    Distance, Depth = CastValue(tuple[object, ...], Native)
    Driver, _, Length = Document.parameters
    if (
        type(Distance) is not float
        or type(Depth) is not float
        or RequireScalar(Distance) <= 0
        or RequireScalar(Depth) <= 0
        or Distance / 0.001 != Driver.value.value
        or Depth / 0.001 != Length.value.value
    ):
        raise ValueError("Original offset lengths differ from their projection")
    return SetOffUnits(OffDesign(Document), Distance, Depth, "m")
