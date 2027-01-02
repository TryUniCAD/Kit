from dataclasses import replace as ReplaceValue

from pytest import raises as RaisesError

from convert.api.PreviewSlot import StraightSlot
from convert.api.SlotDocument import EditSlot, ReadSlotDesign, SlotDocument
from interchange.Enums.EnumValues import ParameterRole
from interchange.geometry.Models.VectorPlane import PlaneVector


# a plausible scalar can belong to another dimension or encode a different operation on the next edit
def TestSlotDrivers() -> None:
    Design = StraightSlot(PlaneVector(1.0, -6.0), 8.0, 27.0, "centers", 0.0, 3.0)
    Original = SlotDocument(Design)
    assert Original.brep is not None
    Drivers = Original.parameters
    StartX, StartY, Width, Length, Heading, ModeValue, Depth = Drivers
    Altered = (
        (0, ReplaceValue(StartX, value=ReplaceValue(StartX.value, value=True))),
        (2, ReplaceValue(Width, owner_id=Depth.owner_id)),
        (3, ReplaceValue(Length, role=ParameterRole.KDriven)),
        (4, ReplaceValue(Heading, value=ReplaceValue(Heading.value, unit="deg"))),
        (
            5,
            ReplaceValue(
                ModeValue, value=ReplaceValue(ModeValue.value, value="automatic")
            ),
        ),
        (6, ReplaceValue(Depth, value=ReplaceValue(Depth.value, value=9.0))),
    )
    Cases = [Drivers[:-1], Drivers + (Width,), (StartY, StartX) + Drivers[2:]]
    Cases.extend(
        Drivers[:Index] + (Change,) + Drivers[Index + 1 :] for Index, Change in Altered
    )
    for Changes in Cases:
        Broken = ReplaceValue(Original, parameters=Changes)
        with RaisesError(ValueError):
            _ = ReadSlotDesign(Broken)
        with RaisesError(ValueError):
            _ = EditSlot(Broken, Design)
