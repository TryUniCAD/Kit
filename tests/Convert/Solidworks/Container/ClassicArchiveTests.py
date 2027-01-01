from zlib import ZLIB_RUNTIME_VERSION as DeflateRuntime, crc32 as Checksum

from convert.adapters.solidworks.Container.Classic.PartCompression import KClassicMode
from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive


# an archive spanning several blocks must survive ordinary decompression and the next default write
def TestPartPacking() -> None:
    Sequence = b"".join(
        Checksum(str(Index).encode()).to_bytes(4, "little") for Index in range(24000)
    )
    Streams = {
        "Header2": b"short header",
        "Contents/Empty": b"",
        "Contents/Large": Sequence + Sequence[:23000] * 5 + bytes(range(256)) * 300,
        "Contents/Long": b"model" * 55000,
    }
    Original = BuildSldprt(Streams, FormatVersion=4)
    Previous = KClassicMode.set(True)
    try:
        Encoded = BuildSldprt(Streams, FormatVersion=4)
    finally:
        KClassicMode.reset(Previous)
    assert SldprtArchive.from_bytes(Encoded).streams == Streams
    assert BuildSldprt(Streams, FormatVersion=4) == Original
    if "zlib-ng" not in DeflateRuntime:
        assert Encoded == Original
