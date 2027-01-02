from math import cos as Cosine, sin as SineValue

from convert.adapters.solidworks.Archive.Construction.Styles.ReadStyleNum import (
    ReadStyleNum,
)
from interchange.geometry.Models.VectorPlane import PlaneVector


# offsetting both centres by the same normal keeps opposing lines parallel for every heading
def SlotPoints(
    Origin: PlaneVector, Spacing: float, Heading: float, Radius: float
) -> tuple[tuple[float, float], ...]:
    StartX = ReadStyleNum(Origin.x, "slot center x")
    StartY = ReadStyleNum(Origin.y, "slot center y")
    AlongX = Cosine(Heading)
    AlongY = SineValue(Heading)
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
