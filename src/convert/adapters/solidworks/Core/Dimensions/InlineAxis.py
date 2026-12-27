from convert.adapters.solidworks.Container.Archive import (
    ArchiveError,
    KClassRefKind,
    ReadTag,
)
from convert.adapters.solidworks.Core.NativeOperand import NativeOperand
from convert.adapters.solidworks.Core.Records.NativeName import NativeName


# only a class declaration ending at this dimension body establishes a projected axis
def InlineAxis(
    DataValue: bytes,
    NameValue: NativeName,
    Scalar: int,
    Operands: tuple[NativeOperand, ...],
) -> str | None:
    if len(Operands) != 2 or NameValue.offset < 28 or NameValue.text_end + 22 != Scalar:
        return None
    BodyStart = NameValue.offset - 6
    First, Second = Operands
    if (
        First.offset != Scalar + 43
        or Second.offset != First.offset + 12
        or DataValue[BodyStart : BodyStart + 4] != bytes(4)
        or DataValue[NameValue.offset + 2 : NameValue.offset + 5] != b"\xff\xfe\xff"
        or DataValue[NameValue.text_end + 16 : Scalar] != b"\xff\xfe\xff\x00\x00\x00"
        or DataValue[Scalar + 15 : First.offset]
        != bytes(16) + b"\x01\x00\x00\x00\x02\x00" + bytes(6)
        or DataValue[Second.offset + 12 : Second.offset + 22]
        != b"\x01\x00" * 3 + bytes(4)
    ):
        return None
    try:
        ClassTags = tuple(
            ReadTag(DataValue, Offset)
            for Offset in (BodyStart + 4, NameValue.offset, First.offset, Second.offset)
        )
        if any(
            TagValue.kind != KClassRefKind or TagValue.size != 2 or TagValue.index == 0
            for TagValue in ClassTags
        ):
            return None
        if len({TagValue.index for TagValue in ClassTags[:3]}) != 3:
            return None
        for ClassName in ("sgPntPntHorDist", "sgPntPntVertDist"):
            Start = BodyStart - 6 - len(ClassName)
            if DataValue[Start : Start + 2] != b"\xff\xff":
                continue
            Header = ReadTag(DataValue, Start)
            if (
                Header.schema == 1
                and Header.class_name == ClassName
                and Start + Header.size == BodyStart
            ):
                return ClassName
    except ArchiveError:
        return None
    return None
