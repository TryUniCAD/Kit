from collections.abc import Mapping, Sequence
from math import isfinite as Finite
from struct import unpack_from as Read

from convert.adapters.solidworks.Core.NativeMarker import NativeMarker

# the same six doubles describe an axis across inline and reused wrapper declarations
KAxis = tuple[float, float, float, float, float, float]


# the temporary axis declaration sits between two enclosing reference classes
KDeclaration = bytes.fromhex("ffff01000f00") + b"moTempAxisRef_w"


# unnamed planar points can carry an axis even when their generating face is unresolved
def ProxyAxes(
    Data: bytes,
    Markers: Sequence[NativeMarker],
    Proxies: Mapping[int, tuple[float, float]],
) -> dict[int, KAxis]:
    if not Proxies:
        return {}
    Index = Data.find(KDeclaration)
    End = Index + len(KDeclaration)
    if Index < 2 or End + 4 > len(Data) or Data.find(KDeclaration, End) >= 0:
        return {}
    Result: dict[int, KAxis] = {}
    for Marker in Markers:
        Local = Proxies.get(Marker.offset)
        if Local is None or Marker.offset + 37 < Index:
            continue
        Raw = Marker.data
        Inline = Marker.offset + 37 == Index
        After = 37 + len(KDeclaration) if Inline else 39
        Label = Raw.find(bytes.fromhex("fffeff"), 37)
        if Label < After + 187:
            continue
        Layout = Read("<I", Raw, Label - 87)[0]
        if Layout not in (9000, 11000, 13000):
            continue
        if Layout == 11000:
            Prefix = Raw[Label - 103 : Label - 63]
            Alternate = (
                Prefix[:16]
                + bytes.fromhex("28230000")
                + Prefix[20:]
                + Raw[Label - 63 : Label - 7]
            )
            if (
                Data.find(Prefix, 0, Marker.offset) < 0
                and Data.find(Alternate, 0, Marker.offset) < 0
            ):
                continue
        if Layout == 13000:
            FeatureTag = bytes.fromhex("ffff01000f00") + b"moCompFeature_c"
            if (
                Inline
                or Raw[After : After + 2] != Data[End : End + 2]
                or Data.count(FeatureTag + Raw[After + 2 : After + 6], 0, Marker.offset)
                != 1
                or Data.find(Raw[35:46], End, Marker.offset) < 0
            ):
                continue
        elif Raw[After : After + 4] != Data[End : End + 4]:
            continue
        if (
            Raw[35:37] != Data[Index - 2 : Index]
            or not Inline
            and not 0x8000 < Read("<H", Raw, 37)[0] < 0xFFFF
        ):
            continue
        if Raw[After + 4 : After + 11] != (
            bytes.fromhex("02000000000000")
            if Inline
            else bytes.fromhex("02000000400000")
        ) or Raw[After + 19 : After + 84] != bytes(28) + bytes.fromhex(
            "ff"
        ) * 16 + bytes(
            21
        ):
            continue
        if (
            Raw[Label : Label + 4] != bytes.fromhex("fffeff00")
            or Raw[Label - 103 : Label - 87] != bytes.fromhex("c7cfffff") * 3 + bytes(4)
            or Raw[Label - 83 : Label - 63] != bytes(20)
            or Raw[Label - 7 : Label] != bytes(7)
        ):
            continue
        Scale, X, Y, Z, U, V, W = Read("<7d", Raw, Label - 63)
        if (
            not Finite(Scale)
            or Scale <= 0
            or not all(Finite(Value) for Value in (X, Y, Z, U, V, W))
        ):
            continue
        if abs(U * U + V * V + W * W - 1) > 1e-12:
            continue
        Projection = sorted(
            abs(Value)
            for Value, Component in ((X, U), (Y, V), (Z, W))
            if abs(Component) < 1e-12
        )
        if Projection == sorted((abs(Local[0]), abs(Local[1]))):
            Result[Marker.offset] = (X, Y, Z, U, V, W)
    return Result


# the primary surface precedes boundary references with potentially different producer features
def AxisReference(Item: NativeMarker) -> tuple[int, int, int, int] | None:
    if Item.ProxyAxis is None:
        return None
    Raw = Item.data
    Face = 123 + (len(KDeclaration) - 2 if Raw.startswith(KDeclaration, 37) else 0)
    Tag, Kind, Reserved, Count, Flags = Read("<H4I", Raw, Face)
    if (
        not 0x8000 < Tag < 0xFFFF
        or (Kind, Reserved, Flags) != (1, 0, 512)
        or not 3 <= Count <= 64
    ):
        return None
    if Raw[Face + 22 : Face + 30] != Raw[Face + 30 : Face + 38] or Raw[
        Face + 38 : Face + 40
    ] != bytes(2):
        return None
    Index = Face + 40
    Surface, Null, Reference, FileId, Producer, TimeWord = Read("<4HiI", Raw, Index)
    if (
        Null != 0
        or not 0x8000 < Surface < 0xFFFF
        or not 0x8000 < Reference < 0xFFFF
        or len({Tag, Surface, Reference}) != 3
        or not 0 < FileId < 0x7FFF
        or Producer <= 0
        or TimeWord == 0
    ):
        return None
    return Index + 4, int(FileId), int(Producer), int(TimeWord)
