from zlib import decompressobj as DecompressObj, error as ZlibError

from convert.adapters.solidworks.Archive.Bodies.Blocks.BlockRefusal import BlockRefusal


# a chunk must expand to its declared size with no hidden data after the stream
def InflateChunk(PackedData: bytes, UnpackedSize: int) -> bytes:
    Inflater = DecompressObj()
    try:
        ChunkData = Inflater.decompress(PackedData, UnpackedSize + 1)
    except ZlibError as ErrorInfo:
        raise BlockRefusal("chunk data") from ErrorInfo
    if (
        len(ChunkData) != UnpackedSize
        or not Inflater.eof
        or Inflater.unused_data
        or Inflater.unconsumed_tail
    ):
        raise BlockRefusal("chunk size")
    return ChunkData
