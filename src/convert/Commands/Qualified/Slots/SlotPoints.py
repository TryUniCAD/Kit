from convert.Commands.Qualified.Slots.ReadSlotNum import ReadSlotNum
from convert.Geometry.Planar.RoundTrig import RoundTrig
from interchange.geometry.Models.VectorPlane import PlaneVector


# offsetting both centres by the same normal keeps opposing lines parallel for every heading
def SlotPoints(
    Origin: PlaneVector, Spacing: float, Heading: float, Radius: float
) -> tuple[tuple[float, float], ...]:
    StartX = ReadSlotNum(Origin.x, "slot center x")
    StartY = ReadSlotNum(Origin.y, "slot center y")
    AlongX, AlongY = RoundTrig(Heading)
    FinishX = StartX + Spacing * AlongX
    FinishY = StartY + Spacing * AlongY
    NormalX = -Radius * AlongY
    NormalY = Radius * AlongX
    return (
        (StartX - NormalX, StartY - NormalY),
        (FinishX - NormalX, FinishY - NormalY),
        (FinishX + NormalX, FinishY + NormalY),
        (StartX + NormalX, StartY + NormalY),
        (StartX, StartY),
        (FinishX, FinishY),
    )
