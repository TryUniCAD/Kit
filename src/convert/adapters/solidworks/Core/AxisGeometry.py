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
def ReadAxis(Data: bytes, Tags: tuple[tuple[int, int], ...]) -> AxisGeometry | None:
    Candidates = list(Tags)
    if not Candidates:
        ZeroTail = bytes(10)
        At = Data.find(ZeroTail, 4)
        while At >= 4 and At + 12 <= len(Data):
            Tag = At + 10
            if Data[At - 4] in (4, 5) and Data[At - 3 : At] == bytes(3):
                if 128 <= Data[Tag + 1] < 255:
                    Candidates.append((Tag, Tag + 2))
            At = Data.find(ZeroTail, At + 1)
    Found = []
    for Tag, Offset in Candidates:
        if Tag < 38 or Offset + KAxisBody.size > len(Data):
            continue
        if Data[Tag - 38 : Tag - 14] != Data[Offset : Offset + 24]:
            continue
        Values = KAxisBody.unpack_from(Data, Offset)
        if not all(map(IsFinite, Values)) or not IsClose(Hypot(*Values[8:11]), 1.0):
            continue
        First = LinePoint(Values[11:14], Values[8:11], -Values[6])
        Last = LinePoint(Values[11:14], Values[8:11], Values[7])
        if PointsAgree((*First, *Last), Values[:6]):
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
def PointsAgree(First: tuple[float, ...], Last: tuple[float, ...]) -> bool:
    return all(
        IsClose(A, B, rel_tol=1e-10, abs_tol=1e-12)
        for A, B in zip(First, Last, strict=True)
    )


# a pattern direction can point to an axis owner or carry a finite line directly
def ReadPatternLine(
    Data: bytes,
    Start: int,
    End: int,
    AxisBody: int | None,
    Axes: dict[int, AxisGeometry],
) -> AxisGeometry | None:
    Footer = Data.find(KLineFooter, Start, End)
    if Footer < 0 or Data.find(KLineFooter, Footer + len(KLineFooter), End) >= 0:
        return None
    VersionAt = Footer + len(KLineFooter)
    Version = int.from_bytes(Data[VersionAt : VersionAt + 4], "little")
    Offset = Footer + (36 if Version >= 19000 else 32)
    if Offset + KLineBody.size > End:
        return None
    First, Last, *Pose = KLineBody.unpack_from(Data, Offset)
    Origin, Direction = tuple(Pose[:3]), tuple(Pose[3:])
    if (
        not all(map(IsFinite, (First, Last, *Pose)))
        or First == Last
        or not IsClose(Hypot(*Direction), 1.0)
    ):
        return None
    Endpoints = (
        *LinePoint(Origin, Direction, First),
        *LinePoint(Origin, Direction, Last),
    )
    if not all(map(IsFinite, Endpoints)):
        return None
    if AxisBody is not None and AxisBody + 93 <= Footer:
        Owner = int.from_bytes(Data[AxisBody + 85 : AxisBody + 89], "little")
        Axis = Axes.get(Owner)
        if Axis is not None and PointsAgree(Endpoints, Axis.Endpoints):
            return AxisGeometry(Offset, KLineBody.size, Endpoints, Owner)
        return None
    return AxisGeometry(Offset, KLineBody.size, Endpoints)
