from math import cos as Cosine, isfinite as IsFinite, pi as HalfTurn, sin as SineValue

from convert.Commands.Qualified.Slots.MakeSlotPreview import CheckLengthMode
from convert.Commands.Qualified.SlotSketches.SlotDesigns import LineSlot
from convert.adapters.solidworks.Archive.Construction.Styles.ReadStyleNum import (
    ReadStyleNum,
)
from interchange.geometry.Models.VectorPlane import PlaneVector


# the fixed point must be explicit because a width edit can move either centre
def CheckAnchorMode(ModeValue: object) -> None:
    if type(ModeValue) is not str or ModeValue not in ("start", "center"):
        raise ValueError("A straight slot requires a start or center anchor")


# convert the two independent length conventions to a directed centre segment before offsetting the sides
def LinePlacement(Design: LineSlot) -> tuple[PlaneVector, float, float, float]:
    if type(Design) is not LineSlot or type(Design.Anchor) is not PlaneVector:
        raise ValueError("A straight slot requires a planar anchor")
    CheckAnchorMode(Design.AnchorMode)
    CheckLengthMode(Design.LengthMode)
    AnchorX = ReadStyleNum(Design.Anchor.x, "slot anchor x")
    AnchorY = ReadStyleNum(Design.Anchor.y, "slot anchor y")
    Heading = ReadStyleNum(Design.Heading, "slot heading")
    if abs(Heading) > HalfTurn:
        raise ValueError("Slot heading must be between minus pi and pi radians")
    Width = ReadStyleNum(Design.Width, "slot width", 0.0)
    Length = ReadStyleNum(Design.Length, "slot length", 0.0)
    if Design.LengthMode == "centers":
        Spacing, Overall = Length, Length + Width
    else:
        Spacing, Overall = Length - Width, Length
    if Spacing <= 0.0 or not IsFinite(Overall) or Overall <= max(Spacing, Width):
        raise ValueError(
            "Slot length must resolve two distinct caps and a positive width"
        )
    if Design.AnchorMode == "center":
        AnchorX -= Spacing / 2 * Cosine(Heading)
        AnchorY -= Spacing / 2 * SineValue(Heading)
    return PlaneVector(AnchorX, AnchorY), Spacing, Heading, Width / 2
