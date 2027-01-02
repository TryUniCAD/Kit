from convert.adapters.solidworks.Archive.Bodies.Blocks.BlockLimits import (
    KPackedLimit,
    KTotalLimit,
    KUnpackedLimit,
)
from convert.adapters.solidworks.Archive.Bodies.Blocks.BlockRefusal import BlockRefusal
from convert.adapters.solidworks.Archive.Bodies.Blocks.InflateChunk import InflateChunk
from convert.adapters.solidworks.Archive.Reading.BinaryReader import BinaryReader


# chunk heads must stay inside the declared body and end with an exact double zero
def ReadChunksMut(
    Cursor: BinaryReader, EndOffset: int
) -> tuple[list[list[int]], bytes]:
    Chunks: list[list[int]] = []
    BodyData = bytearray()
    while True:
        if Cursor.OffsetValue + 8 > EndOffset:
            raise BlockRefusal("missing terminator")
        UnpackedSize, PackedSize = Cursor.ReadUnsigned(4), Cursor.ReadUnsigned(4)
        if UnpackedSize > KUnpackedLimit or PackedSize > KPackedLimit:
            raise BlockRefusal("chunk limits")
        if UnpackedSize == 0 or PackedSize == 0:
            if UnpackedSize or PackedSize:
                raise BlockRefusal("half terminator")
            return Chunks, bytes(BodyData)
        if Cursor.OffsetValue + PackedSize + 8 > EndOffset:
            raise BlockRefusal("chunk past the body")
        BodyData += InflateChunk(Cursor.TakeBytes(PackedSize), UnpackedSize)
        Chunks.append([UnpackedSize, PackedSize])
        if len(BodyData) > KTotalLimit:
            raise BlockRefusal("total size")
