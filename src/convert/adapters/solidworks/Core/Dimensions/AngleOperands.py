from math import (
    atan2 as AtanTwo,
    degrees as Degrees,
    isclose as IsClose,
    isfinite as IsFinite,
    pi as KPiValue,
)
from struct import unpack_from as UnpackFrom

from convert.adapters.solidworks.Container.Format import KSerializedStringMarker
from interchange.geometry.Models.GeometryCurves import LineGeometry


# the declared angular parameter can be inline or reused before the first dimension name
def AngleCode(DataValue: bytes, EndOffset: int) -> int | None:
    Header = bytes.fromhex("ffff01000900") + b"sgAnglDim" + bytes(4)
    Start = DataValue.find(Header, 0, EndOffset)
    if Start < 0 or DataValue.find(Header, Start + 1, EndOffset) >= 0:
        return None
    BodyStart = Start + len(Header)
    Definition = bytes.fromhex("ffff01001200") + b"moAngleParameter_c"
    if DataValue.startswith(Definition, BodyStart):
        BodyStart += len(Definition)
    elif (
        BodyStart + 2 <= EndOffset
        and 0x8000 < UnpackFrom("<H", DataValue, BodyStart)[0] < 0xFFFF
    ):
        BodyStart += 2
    else:
        return None
    if (
        BodyStart + 6 > EndOffset
        or DataValue[BodyStart + 2 : BodyStart + 5] != KSerializedStringMarker
    ):
        return None
    Scalar = BodyStart + 6 + 2 * DataValue[BodyStart + 5] + 22
    if Scalar + 77 > EndOffset or DataValue[Scalar - 6 : Scalar] != bytes.fromhex(
        "fffeff000000"
    ):
        return None
    if DataValue[Scalar + 31 : Scalar + 37] != bytes.fromhex("020000000200"):
        return None
    First, Second = UnpackFrom("<H10xH", DataValue, Scalar + 43)
    if not 0x8000 < First < 0xFFFF or First != Second:
        return None
    if any(
        DataValue[Scalar + StartAt : Scalar + StartAt + 8]
        != bytes.fromhex("ffffffff00000000")
        for StartAt in (47, 59)
    ):
        return None
    return int(First)


# the signed turn from the first directed edge must match both radians and the displayed degree value
def IsMatchingTurn(
    First: LineGeometry,
    Second: LineGeometry,
    Radians: float | None,
    Display: float,
    Supplementary: bool = False,
) -> bool:
    if Radians is None or not 0 < Radians < KPiValue:
        return False
    FirstX = First.end.x - First.start.x
    FirstY = First.end.y - First.start.y
    SecondX = Second.end.x - Second.start.x
    SecondY = Second.end.y - Second.start.y
    Cross = FirstX * SecondY - FirstY * SecondX
    DotValue = FirstX * SecondX + FirstY * SecondY
    return (
        IsFinite(Cross)
        and IsFinite(DotValue)
        and Cross > 0
        and IsClose(
            AtanTwo(Cross, -DotValue if Supplementary else DotValue),
            Radians,
            rel_tol=0.0,
            abs_tol=1e-10,
        )
        and IsClose(Degrees(Radians), Display, rel_tol=0.0, abs_tol=1e-8)
    )


# an inline handle definition followed by a local reference declares the stream line class
def InlineLineCode(DataValue: bytes, EndOffset: int) -> int | None:
    Header = bytes.fromhex("ffff01000c00") + b"sgLineHandle"
    Index = DataValue.find(Header, 0, EndOffset)
    if Index < 0 or DataValue.find(Header, Index + 1, EndOffset) >= 0:
        return None
    BodyStart = Index + len(Header)
    if BodyStart + 22 > EndOffset:
        return None
    First, Owner, Flags, ClassCode, Second, Other, Extra = UnpackFrom(
        "<HiiHHii", DataValue, BodyStart
    )
    if (
        (Owner, Flags, Other, Extra) != (-1, 0, -1, 0)
        or First == Second
        or not 0x8000 < ClassCode < 0xFFFF
    ):
        return None
    return int(ClassCode)
