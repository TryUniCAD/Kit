from dataclasses import dataclass as Dataclass
from math import hypot as Hypot, isclose as IsClose, isfinite as IsFinite
from struct import Struct


# endpoint coordinates need their own provenance apart from authored dimensions
@Dataclass(frozen=True, slots=True)
class AxisGeometry:
    Offset: int
    Size: int
    Endpoints: tuple[float, ...]
    Owner: int | None = None


# the common axis body records endpoints separately from the line and its stations
KAxisBody = Struct("<14d")

# line reference tails preserve two stations and the point and unit direction
KLineBody = Struct("<8d")

# the saved reference footer separates variable topology records from line geometry
KLineFooter = Struct("<iiiI").pack(-12345, -12345, -12345, 0)


# independent line and point copies let unsupported axis layouts fail closed
def ReadAxis(
    RawData: bytes, AxisTags: tuple[tuple[int, int], ...]
) -> AxisGeometry | None:
    Candidates = list(AxisTags)
    if not Candidates:
        ZeroTail = bytes(10)
        Index = RawData.find(ZeroTail, 4)
        while Index >= 4 and Index + 12 <= len(RawData):
            TagOffset = Index + 10
            if RawData[Index - 4] in (4, 5) and RawData[Index - 3 : Index] == bytes(3):
                if 128 <= RawData[TagOffset + 1] < 255:
                    Candidates.append((TagOffset, TagOffset + 2))
            Index = RawData.find(ZeroTail, Index + 1)
    Found: list[AxisGeometry] = []
    for TagOffset, Offset in Candidates:
        if TagOffset < 38 or Offset + KAxisBody.size > len(RawData):
            continue
        if RawData[TagOffset - 38 : TagOffset - 14] != RawData[Offset : Offset + 24]:
            continue
        Values = KAxisBody.unpack_from(RawData, Offset)
        if not all(map(IsFinite, Values)) or not IsClose(Hypot(*Values[8:11]), 1.0):
            continue
        First = LinePoint(Values[11:14], Values[8:11], -Values[6])
        LastPoint = LinePoint(Values[11:14], Values[8:11], Values[7])
        if IsPointMatch((*First, *LastPoint), Values[:6]):
            Found.append(AxisGeometry(Offset, 48, Values[:6]))
    return Found[0] if len(Found) == 1 else None


# finite line stations need evaluation in model coordinates
def LinePoint(
    Origin: tuple[float, ...], Direction: tuple[float, ...], Station: float
) -> tuple[float, ...]:
    return tuple(
        Coordinate + Station * Component
        for Coordinate, Component in zip(Origin, Direction, strict=True)
    )


# saved points can differ from their reconstructed copies by floating point rounding
def IsPointMatch(First: tuple[float, ...], LastPoint: tuple[float, ...]) -> bool:
    return all(
        IsClose(LeftPoint, RightPoint, rel_tol=1e-10, abs_tol=1e-12)
        for LeftPoint, RightPoint in zip(First, LastPoint, strict=True)
    )


# a pattern direction can point to an axis owner or carry a finite line directly
def ReadPatternLine(
    RawData: bytes,
    Start: int,
    EndOffset: int,
    AxisBody: int | None,
    AxisMap: dict[int, AxisGeometry],
) -> AxisGeometry | None:
    Footer = RawData.find(KLineFooter, Start, EndOffset)
    if (
        Footer < 0
        or RawData.find(KLineFooter, Footer + len(KLineFooter), EndOffset) >= 0
    ):
        return None
    VersionAt = Footer + len(KLineFooter)
    Version = int.from_bytes(RawData[VersionAt : VersionAt + 4], "little")
    Offset = Footer + (36 if Version >= 19000 else 32)
    if Offset + KLineBody.size > EndOffset:
        return None
    First, LastPoint, *LinePose = KLineBody.unpack_from(RawData, Offset)
    Origin, Direction = tuple(LinePose[:3]), tuple(LinePose[3:])
    if (
        not all(map(IsFinite, (First, LastPoint, *LinePose)))
        or First == LastPoint
        or not IsClose(Hypot(*Direction), 1.0)
    ):
        return None
    Endpoints = (
        *LinePoint(Origin, Direction, First),
        *LinePoint(Origin, Direction, LastPoint),
    )
    if not all(map(IsFinite, Endpoints)):
        return None
    if AxisBody is not None and AxisBody + 93 <= Footer:
        Owner = int.from_bytes(RawData[AxisBody + 85 : AxisBody + 89], "little")
        AxisValue = AxisMap.get(Owner)
        if AxisValue is not None and IsPointMatch(Endpoints, AxisValue.Endpoints):
            return AxisGeometry(Offset, KLineBody.size, Endpoints, Owner)
        return None
    return AxisGeometry(Offset, KLineBody.size, Endpoints)
