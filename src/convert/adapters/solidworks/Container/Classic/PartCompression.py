from contextvars import ContextVar
from zlib import compress as Compress, compressobj as MakeCompressor

# this setting belongs to one generation call including all its nested geometry writers
KClassicMode = ContextVar[bool]("solidworks_classic_deflate", default=False)

# the caller must explicitly request reproducible compression without changing ordinary host output
KClassicOption = "solidworks_classic_deflate"

# the quick option reproduces the separate windows compression family without selecting it from a receipt
KQuickOption = "solidworks_quick_deflate"

# a nested sweep partition must use the same quick encoder as its enclosing archive
KQuickMode = ContextVar[bool](KQuickOption, default=False)


# both the outer raw stream and the wrapped geometry must follow the same compression policy
def PackStream(Payload: bytes, IsWrapped: bool) -> bytes:
    if KQuickMode.get():
        from convert.adapters.solidworks.Container.Classic.DeflateQuick import (
            DeflateQuick,
        )

        return DeflateQuick(Payload, IsWrapped)
    if KClassicMode.get():
        from convert.adapters.solidworks.Container.Classic.DeflateClassic import (
            DeflateClassic,
        )

        return DeflateClassic(Payload, IsWrapped)
    if IsWrapped:
        return Compress(Payload, level=1)
    Compressor = MakeCompressor(level=1, wbits=-15)
    return Compressor.compress(Payload) + Compressor.flush()
