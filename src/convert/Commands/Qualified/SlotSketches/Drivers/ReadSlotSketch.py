from typing import Literal, cast as CastValue

from convert.Commands.Qualified.Slots.MakeSlotPreview import CheckLengthMode
from convert.Commands.Qualified.Slots.ReadSlotInputs import ReadSlotNumber
from convert.Commands.Qualified.SlotSketches.LinePlacement import CheckAnchorMode
from convert.Commands.Qualified.SlotSketches.SlotDesigns import (
    CenterArcSlot,
    KSlotDesign,
    LineSlot,
    ThreePointSlot,
)
from interchange.document.Models.DocumentModel import CadDocument
from interchange.geometry.Models.VectorPlane import PlaneVector


# the declared construction mode selects which values are independent even for coincident profiles
def ReadSlotSketch(Document: CadDocument) -> KSlotDesign:
    (Profile,) = Document.sketches
    SlotKind = Profile.attributes["slot.kind"]
    Values = tuple(Entry.value.value for Entry in Document.parameters)
    if SlotKind in ("straight-slot", "centerpoint-straight-slot"):
        AnchorX, AnchorY, AnchorMode, Width, Length, LengthMode, Heading = Values
        CheckAnchorMode(AnchorMode)
        CheckLengthMode(LengthMode)
        return LineSlot(
            PlaneVector(ReadSlotNumber(AnchorX), ReadSlotNumber(AnchorY)),
            CastValue(Literal["start", "center"], AnchorMode),
            ReadSlotNumber(Width),
            ReadSlotNumber(Length),
            CastValue(Literal["centers", "overall"], LengthMode),
            ReadSlotNumber(Heading),
        )
    Numbers = tuple(ReadSlotNumber(Value) for Value in Values)
    if SlotKind == "centerpoint-arc-slot":
        CenterX, CenterY, Radius, StartAngle, Sweep, ArcWidth = Numbers
        return CenterArcSlot(
            PlaneVector(CenterX, CenterY), Radius, StartAngle, Sweep, ArcWidth
        )
    if SlotKind == "three-point-arc-slot":
        StartX, StartY, ThroughX, ThroughY, FinishX, FinishY, PointWidth = Numbers
        return ThreePointSlot(
            PlaneVector(StartX, StartY),
            PlaneVector(ThroughX, ThroughY),
            PlaneVector(FinishX, FinishY),
            PointWidth,
        )
    raise ValueError("Unknown slot construction mode")
