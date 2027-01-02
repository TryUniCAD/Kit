from convert.adapters.solidworks.Archive.Bodies.Blocks.BlockLimits import (
    KBlockMarker,
    KMinimumLength,
    KSkipLength,
)
from convert.adapters.solidworks.Archive.Bodies.Blocks.BlockRefusal import BlockRefusal
from convert.adapters.solidworks.Archive.Reading.BinaryReader import BinaryReader


# both stored lengths and the class marker must agree before any chunk is trusted
def ReadHeadMut(Cursor: BinaryReader) -> tuple[int, int, int]:
    LengthValue = int.from_bytes(Cursor.TakeBytes(4), "little", signed=True)
    EndOffset = Cursor.OffsetValue + LengthValue
    if LengthValue == KSkipLength:
        raise BlockRefusal("skipped body marker")
    if LengthValue < KMinimumLength:
        raise BlockRefusal(f"length {LengthValue}")
    if LengthValue > Cursor.GetRemaining():
        raise BlockRefusal("length past the stream")
    KernelType = Cursor.ReadUnsigned(1)
    if KernelType != 0:
        raise BlockRefusal(f"kernel {KernelType}")
    InnerLength = Cursor.ReadUnsigned(4)
    if Cursor.OffsetValue + InnerLength != EndOffset:
        raise BlockRefusal("inner length")
    if Cursor.TakeBytes(16) != KBlockMarker:
        raise BlockRefusal("block marker")
    return LengthValue, KernelType, InnerLength
