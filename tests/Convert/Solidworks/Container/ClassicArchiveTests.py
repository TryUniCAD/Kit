from zlib import ZLIB_RUNTIME_VERSION as DeflateRuntime, crc32 as Checksum

from convert.adapters.solidworks.Container.Classic.PartCompression import KClassicMode
from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from convert.Geometry.Parasolid import DecodePartData, EncodePartData


# an archive spanning several blocks must survive ordinary decompression and the next default write
def TestPartPacking() -> None:
    Sequence = b"".join(
        Checksum(str(Index).encode()).to_bytes(4, "little") for Index in range(24000)
    )
    Streams = {
        "Header2": b"short header",
        "Contents/Empty": b"",
        "Contents/Large": b"PS\x00\x00"
        + Sequence
        + Sequence[:23000] * 5
        + bytes(range(256)) * 300,
        "Contents/Long": b"model" * 55000,
    }
    Original = BuildSldprt(Streams, FormatVersion=4)
    Previous = KClassicMode.set(True)
    try:
        Encoded = BuildSldprt(Streams, FormatVersion=4)
        Wrapped = EncodePartData(Streams["Contents/Large"])
    finally:
        KClassicMode.reset(Previous)
    Archive = SldprtArchive.from_bytes(Encoded)
    assert Archive.streams == Streams
    (Large,) = (Record for Record in Archive.records if Record.name == "Contents/Large")
    (Partition,) = DecodePartData(Wrapped)
    assert Partition.data == Large.data
    Start = Partition.compressed_offset
    Packed = Wrapped[Start : Start + Partition.compressed_size]
    Offset = Large.payload_offset
    assert Packed[2:-4] == Encoded[Offset : Offset + Large.compressed_size]
    assert BuildSldprt(Streams, FormatVersion=4) == Original
    if "zlib-ng" not in DeflateRuntime:
        assert Encoded == Original
        assert Wrapped == EncodePartData(Streams["Contents/Large"])
