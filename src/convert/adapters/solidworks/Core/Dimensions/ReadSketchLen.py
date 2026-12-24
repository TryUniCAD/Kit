from dataclasses import replace as Replace
from decimal import Context, Decimal, ROUND_HALF_UP, localcontext
from math import hypot as Hypot, isclose as IsClose
from re import fullmatch as FullMatch
from struct import unpack_from as UnpackFrom

from convert.adapters.solidworks.Core.LinearDisplay import LinearDisplay
from convert.adapters.solidworks.Core.NativeDimension import NativeDimension
from convert.adapters.solidworks.Core.NativeMarker import NativeMarker
from convert.adapters.solidworks.Core.NativeScalar import NativeScalar

# the framed backup label identifies the saved system origin proxy
KOriginLabel = b"\xff\xfe\xff\x0d" + "Point1@Origin".encode("utf-16le")


# a point handle must resolve uniquely inside the owning sketch
def ReadLenPoint(
    Markers: tuple[NativeMarker, ...], SlotValue: int
) -> tuple[float, float] | None:
    Matches = tuple(
        Marker
        for Marker in Markers
        if Marker.object_index == SlotValue + 1
        and Marker.profile_role == 1
        and Marker.locus == "04000200"
        and (Marker.semantic == "point" or Marker.data.count(KOriginLabel) == 1)
    )
    if len(Matches) != 1:
        return None
    (Marker,) = Matches
    if Marker.semantic == "point":
        return Marker.coordinates_metres
    LabelStart = Marker.data.index(KOriginLabel)
    if (
        Marker.coordinates_metres is not None
        or LabelStart < 28
        or Marker.data[LabelStart - 28 : LabelStart] != bytes(28)
    ):
        return None
    return (0.0, 0.0)


# the typed record gives both local point operands of the named metre scalar
def ReadLenSlots(Trailer: bytes) -> tuple[int, int] | None:
    if (
        len(Trailer) != 60
        or Trailer[:3] != bytes(3)
        or Trailer[7:24] != bytes(17)
        or Trailer[24:36] != b"\x01\x00\x00\x00\x02" + bytes(7)
    ):
        return None
    First, LeftSlot, LeftOwner, LeftFlags, Second, Right, RightOwner, RightFlags = (
        UnpackFrom("<HHiIHHiI", Trailer, 36)
    )
    if (
        not 0x8000 < First < 0xFFFF
        or First != Second
        or LeftSlot == Right
        or not 0 <= LeftSlot < 0x777F
        or not 0 <= Right < 0x777F
        or (LeftOwner, RightOwner, LeftFlags, RightFlags) != (-1, -1, 0, 0)
    ):
        return None
    return LeftSlot, Right


# independent saved point coordinates and rounded display text must corroborate the owned scalar
def ReadSketchLen(
    Dimension: NativeDimension,
    Scalar: NativeScalar,
    Trailer: bytes,
    Markers: tuple[NativeMarker, ...],
    Display: LinearDisplay,
    Stream: str,
) -> NativeDimension:
    Source = Dimension.source_text.strip()
    Precision = Display.Decimals
    if (
        Precision is None
        or not 0 <= Precision <= 12
        or not FullMatch(r"[0-9]{1,12}(?:[.][0-9]{1,12})?", Source)
    ):
        return Dimension
    Slots = ReadLenSlots(Trailer)
    if Slots is None:
        return Dimension
    Start = ReadLenPoint(Markers, Slots[0])
    EndValue = ReadLenPoint(Markers, Slots[1])
    if (
        Start is None
        or EndValue is None
        or not IsClose(
            Hypot(EndValue[0] - Start[0], EndValue[1] - Start[1]),
            Scalar.value,
            rel_tol=1e-10,
            abs_tol=1e-13,
        )
    ):
        return Dimension
    with localcontext(Context(prec=34, rounding=ROUND_HALF_UP)):
        Millimetres = Decimal(str(Scalar.value)) * 1000
        if Millimetres.quantize(Decimal(1).scaleb(-Precision)) != Decimal(Source):
            return Dimension
    return Replace(
        Dimension,
        value_mm=float(Millimetres),
        native_value=Scalar.value,
        native_offset=Scalar.value_offset,
        native_role=Scalar.role,
        native_stream=Stream,
    )
