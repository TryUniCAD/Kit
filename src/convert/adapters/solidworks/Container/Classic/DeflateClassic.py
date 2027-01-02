from zlib import adler32 as AdlerSum

from convert.adapters.solidworks.Container.Classic.BitOutput import BitOutput
from convert.adapters.solidworks.Container.Classic.EmitBlockMut import EmitBlockMut
from convert.adapters.solidworks.Container.Classic.FindTokens import FindTokens


# the default compressor memory level reserves one slot in its fourteen bit token buffer
def DeflateClassic(Payload: bytes, IsWrapped: bool) -> bytes:
    Output = BitOutput(bytearray())
    if IsWrapped:
        Output.Buffer.extend((120, 1))
    Start = 0
    Finish = 0
    Tokens: list[tuple[int, int]] = []
    for Token in FindTokens(Payload):
        Tokens.append(Token)
        Finish += Token[0] if Token[1] else 1
        if len(Tokens) == 16383:
            EmitBlockMut(Output, Payload, Start, Finish, Tokens, False)
            Start = Finish
            Tokens.clear()
    EmitBlockMut(Output, Payload, Start, Finish, Tokens, True)
    Output.AlignMut()
    if IsWrapped:
        Output.Buffer.extend(AdlerSum(Payload).to_bytes(4, "big"))
    return bytes(Output.Buffer)
