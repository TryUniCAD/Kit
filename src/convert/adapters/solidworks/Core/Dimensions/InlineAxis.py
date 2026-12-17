from convert.adapters.solidworks.Container.Archive import (
    ArchiveError,
    KClassRefKind,
    ReadTag,
)
from convert.adapters.solidworks.Core.NativeOperand import NativeOperand
from convert.adapters.solidworks.Core.Records.NativeName import NativeName


# only a class declaration ending at this dimension body establishes a projected axis
def InlineAxis(
    Data: bytes, Name: NativeName, Scalar: int, Operands: tuple[NativeOperand, ...]
) -> str | None:
    if len(Operands) != 2 or Name.offset < 28 or Name.text_end + 22 != Scalar:
        return None
    Body = Name.offset - 6
    First, Second = Operands
    if (
        First.offset != Scalar + 43
        or Second.offset != First.offset + 12
        or Data[Body : Body + 4] != bytes(4)
        or Data[Name.offset + 2 : Name.offset + 5] != b"\xff\xfe\xff"
        or Data[Name.text_end + 16 : Scalar] != b"\xff\xfe\xff\x00\x00\x00"
        or Data[Scalar + 15 : First.offset]
        != bytes(16) + b"\x01\x00\x00\x00\x02\x00" + bytes(6)
        or Data[Second.offset + 12 : Second.offset + 22] != b"\x01\x00" * 3 + bytes(4)
    ):
        return None
    try:
        Tags = tuple(
            ReadTag(Data, Offset)
            for Offset in (Body + 4, Name.offset, First.offset, Second.offset)
        )
        if any(
            Tag.kind != KClassRefKind or Tag.size != 2 or Tag.index == 0 for Tag in Tags
        ):
            return None
        if len({Tag.index for Tag in Tags[:3]}) != 3:
            return None
        for ClassName in ("sgPntPntHorDist", "sgPntPntVertDist"):
            Start = Body - 6 - len(ClassName)
            if Data[Start : Start + 2] != b"\xff\xff":
                continue
            Header = ReadTag(Data, Start)
            if (
                Header.schema == 1
                and Header.class_name == ClassName
                and Start + Header.size == Body
            ):
                return ClassName
    except ArchiveError:
        return None
    return None
