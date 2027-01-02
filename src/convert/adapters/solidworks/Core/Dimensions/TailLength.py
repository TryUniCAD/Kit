from math import isfinite as IsFinite
from struct import unpack_from as UnpackFrom
from types import MappingProxyType

from convert.adapters.solidworks.Core.NativeDimension import NativeDimension

# a part without sheet metal organizer data closes its last feature with this empty count
KStreamTail = b"\x00" * 4


# a rip ends with its counted body list and its gap and an empty curved rip pointer
def RipGap(RawData: bytes) -> int | None:
    GapOffset = len(RawData) - len(KStreamTail) - 10
    if GapOffset < 6 or RawData[GapOffset + 8 : GapOffset + 10] != b"\x00\x00":
        return None
    ListStarts: list[int] = []
    for Count in range(1, (GapOffset - 4) // 2 + 1):
        Start = GapOffset - 2 * Count - 4
        Reference = UnpackFrom("<H", RawData, GapOffset - 2 * Count)[0]
        if not 0 < Reference < 0x7FFF:
            break
        ClassTag, Stored = UnpackFrom("<2H", RawData, Start)
        if 0x8000 < ClassTag < 0xFFFF and Stored == Count:
            ListStarts.append(Start)
    return GapOffset if len(ListStarts) == 1 else None


# a knit ends with six switches before its tolerance and its ordered gap range
def KnitTolerance(RawData: bytes) -> int | None:
    Offset = len(RawData) - len(KStreamTail) - 24
    if Offset < 24 or any(
        FlagValue not in (0, 1) for FlagValue in UnpackFrom("<6I", RawData, Offset - 24)
    ):
        return None
    MinimumGap, MaximumGap = UnpackFrom("<2d", RawData, Offset + 8)
    return Offset if 0 < MinimumGap <= MaximumGap < 1e6 else None


# keyword text omits these lengths so only the owning native class can name them
KTailLengths = MappingProxyType(
    {
        "moRip_c": ("Gap", RipGap),
        "moSewRefSurface_c": ("KnitTolerance", KnitTolerance),
    }
)


# only the last saved feature has a proven record end so every other position stays unread
def TailLength(
    ClassName: str,
    RawData: bytes,
    FeatureStart: int,
    StreamEnd: int,
    Stream: str,
) -> tuple[NativeDimension, ...]:
    Layout = KTailLengths.get(ClassName)
    if (
        Layout is None
        or FeatureStart + len(RawData) != StreamEnd
        or not RawData.endswith(KStreamTail)
    ):
        return ()
    NameValue, Locate = Layout
    Offset = Locate(RawData)
    if Offset is None:
        return ()
    Value: float = UnpackFrom("<d", RawData, Offset)[0]
    if not IsFinite(Value) or not 0 < Value < 1e6:
        return ()
    return (
        NativeDimension(
            name=NameValue,
            value_mm=Value * 1000,
            kind="length",
            source_text="",
            native_value=Value,
            native_offset=FeatureStart + Offset,
            native_role="native",
            native_stream=Stream,
        ),
    )
