from collections.abc import Mapping, Sequence
from math import isfinite as Finite
from struct import unpack_from as ReadFields

from convert.adapters.solidworks.Container.Format import KSerializedStringMarker
from convert.adapters.solidworks.Core.NativeMarker import NativeMarker

# the same six doubles describe an axis across inline and reused wrapper declarations
KAxis = tuple[float, float, float, float, float, float]


# the temporary axis declaration sits between two enclosing reference classes
KDeclaration = bytes.fromhex("ffff01000f00") + b"moTempAxisRef_w"


# unnamed planar points can carry an axis even when their generating face is unresolved
def ProxyAxes(
    StreamData: bytes,
    Markers: Sequence[NativeMarker],
    Proxies: Mapping[int, tuple[float, float]],
) -> dict[int, KAxis]:
    if not Proxies:
        return {}
    Index = StreamData.find(KDeclaration)
    EndIndex = Index + len(KDeclaration)
    if (
        Index < 2
        or EndIndex + 4 > len(StreamData)
        or StreamData.find(KDeclaration, EndIndex) >= 0
    ):
        return {}
    Result: dict[int, KAxis] = {}
    for Marker in Markers:
        Local = Proxies.get(Marker.offset)
        if Local is None or Marker.offset + 37 < Index:
            continue
        RawData = Marker.data
        Inline = Marker.offset + 37 == Index
        After = 37 + len(KDeclaration) if Inline else 39
        Label = RawData.find(KSerializedStringMarker, 37)
        if Label < After + 187:
            continue
        if not IsAxisLayout(StreamData, Marker, Inline, After, Label, EndIndex):
            continue
        if (
            RawData[35:37] != StreamData[Index - 2 : Index]
            or not Inline
            and not 0x8000 < ReadFields("<H", RawData, 37)[0] < 0xFFFF
        ):
            continue
        if RawData[After + 4 : After + 11] != (
            bytes.fromhex("02000000000000")
            if Inline
            else bytes.fromhex("02000000400000")
        ) or RawData[After + 19 : After + 84] != bytes(28) + bytes.fromhex(
            "ff"
        ) * 16 + bytes(
            21
        ):
            continue
        Position = ReadAxis(RawData, Label, Local)
        if Position is not None:
            Result[Marker.offset] = Position
    return Result


# the primary surface precedes boundary references with potentially different producer features
def AxisReference(EntryValue: NativeMarker) -> tuple[int, int, int, int] | None:
    if EntryValue.ProxyAxis is None:
        return None
    RawData = EntryValue.data
    FaceStart = 123 + (
        len(KDeclaration) - 2 if RawData.startswith(KDeclaration, 37) else 0
    )
    ClassTag, KindCode, Reserved, Count, Flags = ReadFields("<H4I", RawData, FaceStart)
    if (
        not 0x8000 < ClassTag < 0xFFFF
        or (KindCode, Reserved, Flags) != (1, 0, 512)
        or not 3 <= Count <= 64
    ):
        return None
    if RawData[FaceStart + 22 : FaceStart + 30] != RawData[
        FaceStart + 30 : FaceStart + 38
    ] or RawData[FaceStart + 38 : FaceStart + 40] != bytes(2):
        return None
    Index = FaceStart + 40
    Surface, NullValue, Reference, FileId, Producer, TimeWord = ReadFields(
        "<4HiI", RawData, Index
    )
    if (
        NullValue != 0
        or not 0x8000 < Surface < 0xFFFF
        or not 0x8000 < Reference < 0xFFFF
        or len({ClassTag, Surface, Reference}) != 3
        or not 0 < FileId < 0x7FFF
        or Producer <= 0
        or TimeWord == 0
    ):
        return None
    return Index + 4, int(FileId), int(Producer), int(TimeWord)


# the component declaration must corroborate each alternate wrapper before geometry is read
def IsAxisLayout(
    StreamData: bytes,
    Marker: NativeMarker,
    Inline: bool,
    After: int,
    Label: int,
    EndIndex: int,
) -> bool:
    RawData = Marker.data
    Layout = ReadFields("<I", RawData, Label - 87)[0]
    if Layout not in (9000, 11000, 13000):
        return False
    if Layout == 11000:
        Prefix = RawData[Label - 103 : Label - 63]
        Alternate = (
            Prefix[:16]
            + bytes.fromhex("28230000")
            + Prefix[20:]
            + RawData[Label - 63 : Label - 7]
        )
        if (
            StreamData.find(Prefix, 0, Marker.offset) < 0
            and StreamData.find(Alternate, 0, Marker.offset) < 0
        ):
            return False
    if Layout == 13000:
        FeatureTag = bytes.fromhex("ffff01000f00") + b"moCompFeature_c"
        if (
            Inline
            or RawData[After : After + 2] != StreamData[EndIndex : EndIndex + 2]
            or StreamData.count(
                FeatureTag + RawData[After + 2 : After + 6], 0, Marker.offset
            )
            != 1
            or StreamData.find(RawData[35:46], EndIndex, Marker.offset) < 0
        ):
            return False
    elif RawData[After : After + 4] != StreamData[EndIndex : EndIndex + 4]:
        return False
    return True


# unit direction and transverse coordinates independently constrain the spatial payload
def ReadAxis(RawData: bytes, Label: int, Local: tuple[float, float]) -> KAxis | None:
    if (
        RawData[Label : Label + 4] != bytes.fromhex("fffeff00")
        or RawData[Label - 103 : Label - 87] != bytes.fromhex("c7cfffff") * 3 + bytes(4)
        or RawData[Label - 83 : Label - 63] != bytes(20)
        or RawData[Label - 7 : Label] != bytes(7)
    ):
        return None
    Scale, PointX, PointY, PointZ, AxisX, AxisY, AxisZ = ReadFields(
        "<7d", RawData, Label - 63
    )
    if (
        not Finite(Scale)
        or Scale <= 0
        or not all(
            Finite(Value) for Value in (PointX, PointY, PointZ, AxisX, AxisY, AxisZ)
        )
    ):
        return None
    if abs(AxisX * AxisX + AxisY * AxisY + AxisZ * AxisZ - 1) > 1e-12:
        return None
    Projection = sorted(
        abs(Value)
        for Value, Component in ((PointX, AxisX), (PointY, AxisY), (PointZ, AxisZ))
        if abs(Component) < 1e-12
    )
    if Projection == sorted((abs(Local[0]), abs(Local[1]))):
        return (PointX, PointY, PointZ, AxisX, AxisY, AxisZ)
    return None
