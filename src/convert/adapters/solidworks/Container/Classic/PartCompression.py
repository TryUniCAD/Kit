from contextvars import ContextVar
from zlib import compress as Compress, compressobj as MakeCompressor

# this setting belongs to one generation call including all its nested geometry writers
KClassicMode = ContextVar[bool]("solidworks_classic_deflate", default=False)

# the caller must explicitly request reproducible compression without changing ordinary host output
KClassicOption = "solidworks_classic_deflate"


# both the outer raw stream and the wrapped geometry must follow the same compression policy
def PackStream(Payload: bytes, IsWrapped: bool) -> bytes:
    if KClassicMode.get():
        from convert.adapters.solidworks.Container.Classic.DeflateClassic import (
            DeflateClassic,
        )

        return DeflateClassic(Payload, IsWrapped)
    if IsWrapped:
        return Compress(Payload, level=1)
    Compressor = MakeCompressor(level=1, wbits=-15)
    return Compressor.compress(Payload) + Compressor.flush()
