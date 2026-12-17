from math import (
    atan2 as AtanTwo,
    degrees as Degrees,
    isclose as IsClose,
    isfinite as IsFinite,
    pi as KPi,
)
from struct import unpack_from as Read

from interchange.geometry.Models.GeometryCurves import LineGeometry


# the declared angular parameter can be inline or reused before the first dimension name
def AngleCode(Data: bytes, End: int) -> int | None:
    Header = bytes.fromhex("ffff01000900") + b"sgAnglDim" + bytes(4)
    Start = Data.find(Header, 0, End)
    if Start < 0 or Data.find(Header, Start + 1, End) >= 0:
        return None
    Body = Start + len(Header)
    Definition = bytes.fromhex("ffff01001200") + b"moAngleParameter_c"
    if Data.startswith(Definition, Body):
        Body += len(Definition)
    elif Body + 2 <= End and 0x8000 < Read("<H", Data, Body)[0] < 0xFFFF:
        Body += 2
    else:
        return None
    if Body + 6 > End or Data[Body + 2 : Body + 5] != bytes.fromhex("fffeff"):
        return None
    Scalar = Body + 6 + 2 * Data[Body + 5] + 22
    if Scalar + 77 > End or Data[Scalar - 6 : Scalar] != bytes.fromhex("fffeff000000"):
        return None
    if Data[Scalar + 31 : Scalar + 37] != bytes.fromhex("020000000200"):
        return None
    First, Second = Read("<H10xH", Data, Scalar + 43)
    if not 0x8000 < First < 0xFFFF or First != Second:
        return None
    if any(
        Data[Scalar + StartAt : Scalar + StartAt + 8]
        != bytes.fromhex("ffffffff00000000")
        for StartAt in (47, 59)
    ):
        return None
    return int(First)


# the signed turn from the first directed edge must match both radians and the displayed degree value
def MatchesTurn(
    First: LineGeometry,
    Second: LineGeometry,
    Radians: float | None,
    Display: float,
    Supplementary: bool = False,
) -> bool:
    if Radians is None or not 0 < Radians < KPi:
        return False
    X = First.end.x - First.start.x
    Y = First.end.y - First.start.y
    U = Second.end.x - Second.start.x
    V = Second.end.y - Second.start.y
    Cross = X * V - Y * U
    Dot = X * U + Y * V
    return (
        IsFinite(Cross)
        and IsFinite(Dot)
        and Cross > 0
        and IsClose(
            AtanTwo(Cross, -Dot if Supplementary else Dot),
            Radians,
            rel_tol=0.0,
            abs_tol=1e-10,
        )
        and IsClose(Degrees(Radians), Display, rel_tol=0.0, abs_tol=1e-8)
    )


# an inline handle definition followed by a local reference declares the stream line class
def InlineLineCode(Data: bytes, End: int) -> int | None:
    Header = bytes.fromhex("ffff01000c00") + b"sgLineHandle"
    Index = Data.find(Header, 0, End)
    if Index < 0 or Data.find(Header, Index + 1, End) >= 0:
        return None
    Body = Index + len(Header)
    if Body + 22 > End:
        return None
    First, Owner, Flags, Code, Second, Other, Extra = Read("<HiiHHii", Data, Body)
    if (
        (Owner, Flags, Other, Extra) != (-1, 0, -1, 0)
        or First == Second
        or not 0x8000 < Code < 0xFFFF
    ):
        return None
    return int(Code)
