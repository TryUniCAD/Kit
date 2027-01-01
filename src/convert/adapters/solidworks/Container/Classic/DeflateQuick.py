from collections.abc import Iterator
from zlib import adler32 as AdlerSum

from convert.adapters.solidworks.Container.Classic.BitOutput import BitOutput
from convert.adapters.solidworks.Container.Classic.FindTokens import KLookahead
from convert.adapters.solidworks.Container.Classic.MakeSymbols import MakeSymbols
from convert.adapters.solidworks.Container.Classic.QuickTokens import QuickTokens
from convert.adapters.solidworks.Container.Classic.SelectCodes import KFixedCodes


# a streaming write stops at a token boundary while the last lookahead waits for the finish call
def QuickPrefix(
    Tokens: Iterator[tuple[int, int]], Remaining: int
) -> Iterator[tuple[int, int]]:
    while Remaining >= KLookahead:
        Length, Distance = next(Tokens)
        Remaining -= Length if Distance else 1
        yield Length, Distance


# the quick encoder uses a fixed alphabet for both the streaming and finishing blocks
def EmitQuickMut(
    Output: BitOutput, Tokens: Iterator[tuple[int, int]], IsFinal: bool
) -> None:
    Output.WriteBitsMut(2 + int(IsFinal), 3)
    for Symbol, Extra, Width in MakeSymbols(Tokens):
        Output.WriteBitsMut(*KFixedCodes[Symbol])
        if Width:
            Output.WriteBitsMut(Extra, Width)


# wrapped partitions finish in one operation while raw archive streams finish after a separate write
def DeflateQuick(Payload: bytes, IsWrapped: bool) -> bytes:
    Output = BitOutput(bytearray())
    Tokens = QuickTokens(Payload)
    if IsWrapped:
        Output.Buffer.extend((120, 1))
    elif len(Payload) >= KLookahead:
        EmitQuickMut(Output, QuickPrefix(Tokens, len(Payload)), False)
    EmitQuickMut(Output, Tokens, True)
    Output.AlignMut()
    if IsWrapped:
        Output.Buffer.extend(AdlerSum(Payload).to_bytes(4, "big"))
    return bytes(Output.Buffer)
