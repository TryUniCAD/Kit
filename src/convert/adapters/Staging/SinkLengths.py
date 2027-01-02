from io import StringIO as TextStream
from io import TextIOWrapper as TextWrapper

from convert.adapters.Staging.SeekSink import SeekSink


# text files count encoded bytes at the cursor while write counts characters before newline conversion
def SinkLengths(Output: SeekSink, Payload: bytes | str) -> tuple[int, ...]:
    if isinstance(Payload, str):
        if type(Output) is TextWrapper:
            return (
                len(Payload.encode(Output.encoding)),
                len(Payload.replace("\n", "\r\n").encode(Output.encoding)),
            )
        if type(Output) is TextStream:
            return len(Payload), len(Payload) + Payload.count("\n")
    return (len(Payload),)
