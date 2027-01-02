from typing import Literal, cast as CastValue

from convert.Commands.Qualified.Slots.MakeSlotPreview import CheckLengthMode
from convert.Commands.Qualified.Slots.StraightSlot import StraightSlot
from interchange.document.Models.DocumentModel import CadDocument
from interchange.geometry.Models.VectorPlane import PlaneVector


# preserving the primitive number type keeps an integer driver distinct from a boolean or a rounded decimal
def ReadSlotNumber(NumberValue: object) -> float:
    if type(NumberValue) not in (int, float):
        raise ValueError("Slot dimensions must be numbers")
    return CastValue(int | float, NumberValue)


# the parameter sequence holds the independent drivers even when the optional solid is absent
def ReadSlotInputs(Document: CadDocument) -> StraightSlot:
    StartX, StartY, Width, Length, Heading, ModeValue, Depth = (
        Driver.value.value for Driver in Document.parameters
    )
    CheckLengthMode(ModeValue)
    return StraightSlot(
        PlaneVector(ReadSlotNumber(StartX), ReadSlotNumber(StartY)),
        ReadSlotNumber(Width),
        ReadSlotNumber(Length),
        CastValue(Literal["centers", "overall"], ModeValue),
        ReadSlotNumber(Heading),
        ReadSlotNumber(Depth),
    )
