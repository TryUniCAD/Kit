from hashlib import sha256 as ShaDigest

from convert.adapters.solidworks.Archive.Bodies.Blocks.BlockRefusal import BlockRefusal
from convert.adapters.solidworks.Archive.Bodies.Blocks.ReadBlockHeadMut import (
    ReadHeadMut,
)
from convert.adapters.solidworks.Archive.Bodies.Blocks.ReadChunksMut import (
    ReadChunksMut,
)
from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField
from convert.adapters.solidworks.Archive.Bodies.ReadFrame import ReadFrame


# embedded kernel bodies stay carried bytes because no rule here reads their geometry
def ReadBlockMut(FrameValue: ReadFrame, RuleValue: NativeField) -> None:
    Cursor = FrameValue.ReaderValue.Cursor
    StartOffset = Cursor.OffsetValue
    LengthValue, KernelType, InnerLength = ReadHeadMut(Cursor)
    EndOffset = StartOffset + 4 + LengthValue
    Chunks, BodyData = ReadChunksMut(Cursor, EndOffset)
    if Cursor.OffsetValue != EndOffset:
        raise BlockRefusal("bytes after the terminator")
    if not Chunks:
        raise BlockRefusal("no chunks")
    WireData = Cursor.BytesValue[StartOffset:EndOffset]
    FrameValue.ScopeValue.FieldsValue[RuleValue.NameValue] = {
        "length": LengthValue,
        "kernel": KernelType,
        "inner_length": InnerLength,
        "chunks": Chunks,
        "wire": WireData,
        "wire_sha256": ShaDigest(WireData).hexdigest(),
        "unpacked_bytes": len(BodyData),
        "unpacked_sha256": ShaDigest(BodyData).hexdigest(),
        "contents": "carried, not decoded",
    }
